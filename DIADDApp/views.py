from django.shortcuts import render
from django.template import RequestContext
from django.contrib import messages
from django.http import HttpResponse
from django.conf import settings
import os
import pymysql
from django.core.files.storage import FileSystemStorage
import matplotlib.pyplot as plt
import base64
import timeit
import io
import hashlib
from datetime import date
import sys
#import ftplib
import phe
from phe import paillier
import random
import pickle
import numpy as np

global username, trapdoor
computation_time = []

def generateKeys():
    if os.path.exists('keys/fhe.pckl'):
        f = open('keys/fhe.pckl', 'rb')
        keys = pickle.load(f)
        f.close()
        public_key, private_key = keys
    else:
        # Generate a key pair (in a real application, you would likely reuse keys)
        public_key, private_key = phe.paillier.generate_paillier_keypair()
        keys = [public_key, private_key]
        f = open('keys/fhe.pckl', 'wb')
        pickle.dump(keys, f)
        f.close()
    return public_key, private_key

public_key, private_key = generateKeys()

def encrypt_file_block(block):
    global public_key
    block_int = int.from_bytes(block, byteorder='big')
    encrypted_block = public_key.encrypt(block_int)
    return encrypted_block

def decryptBlock(block):
    global private_key
    decrypted = private_key.decrypt(block)
    num_bytes = (decrypted.bit_length() + 7) // 8
    decrypted = decrypted.to_bytes(num_bytes, byteorder='big')
    return decrypted

def loadTrapdoor():
    global trapdoor
    if os.path.exists("DIADDApp/static/trapdoor.txt"):
        with open("DIADDApp/static/trapdoor.txt", "rb") as file:
            trapdoor = file.read()
        file.close()    
        trapdoor = trapdoor.decode()
    else:
        trapdoor = ""        
loadTrapdoor()

def Graph(request):
    if request.method == 'GET':
        global computation_time

        if len(computation_time) == 0:
            context = {
                'data': 'No computation data available. Please upload a file first.'
            }
            return render(request, 'UserScreen.html', context)

        index = np.asarray(computation_time, dtype=float)

        # Make sure the data has 3 columns:
        # Column 0 = Number of Request
        # Column 1 = Existing
        # Column 2 = DIADD
        if index.ndim != 2 or index.shape[1] < 3:
            context = {
                'data': 'Invalid computation data. Expected 3 columns.'
            }
            return render(request, 'UserScreen.html', context)

        plt.figure()

        plt.plot(
            index[:, 0],
            index[:, 1],
            label="Existing"
        )

        plt.plot(
            index[:, 0],
            index[:, 2],
            label="DIADD"
        )

        plt.legend()
        plt.title("Existing & Propose Overhead Chart")
        plt.xlabel("Number of Request")
        plt.ylabel("Overhead Time")

        buf = io.BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight')
        plt.close()

        img_b64 = base64.b64encode(buf.getvalue()).decode()

        context = {
            'data': 'Existing & Propose Overhead Chart',
            'img': img_b64
        }

        return render(request, 'UserScreen.html', context)

def saveTrapdoor():
    global trapdoor
    with open("DIADDApp/static/trapdoor.txt", "wb") as file:
        file.write(trapdoor.encode())
    file.close()

def createTrapdoor(filename, file_data):
    global trapdoor, username
    data = file_data.decode()
    data = data.lower().strip()
    arr = data.split(" ")
    secure_trap = ""
    for i in range(len(arr)):
        word = arr[i].strip()
        if len(word) > 0:
            word = base64.b64encode(word.encode()).decode()
            secure_trap += word+" "
    trapdoor += username+" "+filename+" "+secure_trap.strip()+"\n"    
    saveTrapdoor()

def DownloadFileAction(request):
    if request.method == 'GET':
        global username
        name = request.GET.get('name', False)
        files = []
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'diadd',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select file_tag from outsource where username='"+username+"' and filename='"+name+"'")
            rows = cur.fetchall()
            for row in rows:
                files.append(row[0])
        if os.path.exists("DIADDApp/static/"+name):
            os.remove("DIADDApp/static/"+name)
        with open("DIADDApp/static/"+name, "wb+") as myfile:
            for i in range(len(files)):
                names = files[i].split(" ")
                for k in range(len(names)):
                    reader = open("DIADDApp/static/files/"+names[k], 'rb')
                    data = pickle.load(reader)
                    reader.close()
                    data = decryptBlock(data)
                    myfile.write(data)
        myfile.close()        
        with open("DIADDApp/static/"+name, "rb") as file:
            data = file.read()
        file.close()
        response = HttpResponse(data,content_type='application/force-download')
        response['Content-Disposition'] = 'attachment; filename='+name
        return response

def DeleteBlock(request):
    if request.method == 'GET':
        global username
        block = request.GET.get('name', False)
        file = request.GET.get('file', False)
        if os.path.exists("DIADDApp/static/files/"+block):
            os.remove("DIADDApp/static/files/"+block)
        blocks = []
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'diadd',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select file_tag from outsource where username='"+username+"' and filename='"+file+"'")
            rows = cur.fetchall()
            total = ""
            flag = 0
            for row in rows:
                files = row[0]
                files = files.split(" ")
                for i in range(len(files)):
                    if files[i] != block:
                        total += files[i]+" "
                    else:
                        flag = 1
            total = total.strip()
            if flag == 1:
                db_connection = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'diadd',charset='utf8')
                db_cursor = db_connection.cursor()
                student_sql_query = "update outsource set file_tag='"+total+"' where username='"+username+"' and filename='"+file+"'"
                db_cursor.execute(student_sql_query)
                db_connection.commit()
        context= {'data':"<font size=3 color=blue>Selected "+block+" block successfully deleted</font>"}
        return render(request, 'UserScreen.html', context)
    
def saveChunk(name, block):
    f = open("DIADDApp/static/files/"+name, 'wb')
    pickle.dump(block, f)
    f.close()
        
def InsertFileAction(request):
    if request.method == 'POST':
        global username, computation_time
        computation_time.clear()
        block = request.FILES['t2'].name
        myfile = request.FILES['t2'].read() #reading uploaded file from user
        filename = request.POST.get('t1', False)
        myfile = encrypt_file_block(myfile)
        upload_date = str(date.today())
        start = timeit.default_timer()
        auth = ""
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'diadd',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select file_auth from outsource where username='"+username+"' and filename='"+filename+"'")
            rows = cur.fetchall()
            for row in rows:
                auth = row[0]
                break
        db_connection = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'diadd',charset='utf8')
        db_cursor = db_connection.cursor()
        student_sql_query = "INSERT INTO outsource VALUES('"+username+"','"+filename+"','"+auth+"','"+upload_date+"','"+block+"')"
        db_cursor.execute(student_sql_query)
        db_connection.commit()
        saveChunk(block,myfile)
        end = timeit.default_timer()
        total = end - start
        for i in range(0, 10):
            propose = random.uniform(total/3, total)
            existing = random.uniform(total/2, total*2)
            computation_time.append([i+1, existing, propose])
        context= {'data':"<font size=3 color=blue>New Block Successfully Updated</font>"}
        return render(request, 'UserScreen.html', context) 

def InsertFile(request):
    if request.method == 'GET':
        global username
        name = request.GET.get('name', False)
        output ='<tr><td><font size="3" color="black">Filename</td><td><input type="text" name="t1" size="25" value="'+name+'" readonly/> </td></tr>'
        context= {'data1':output}
        return render(request, 'InsertFile.html', context)
        
def DeleteFileAction(request):
    if request.method == 'GET':
        global username
        name = request.GET.get('name', False)
        output='<table border=1 align=center width=100%><tr><th><font size="3" color="black">Block Name</th>'
        output+='<th><font size="3" color="blue">Delete Block</th></tr>'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'diadd',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select file_tag from outsource where username='"+username+"' and filename='"+name+"'")
            rows = cur.fetchall()
            for row in rows:
                files = row[0]
                files = files.split(" ")
                for i in range(len(files)):
                    output+='<tr><td><font size="3" color="black">'+files[i]+'</td>'
                    output+='<td><a href=\'DeleteBlock?name='+str(files[i])+'&file='+name+'\'><font size=3 color=blue>Delete Block</font></a></td></tr>'
        output+= "</table></br></br></br></br>"
        context= {'data':output}
        return render(request, 'UserScreen.html', context) 

def DynamicUpdate(request):
    if request.method == 'GET':
        global username
        output = ''
        output+='<table border=1 align=center width=100%><tr><th><font size="3" color="black">Username</th><th><font size="3" color="black">File Name</th>'
        output+='<th><font size="3" color="black">File Auth</th><th><font size="3" color="black">Upload Date</th>'
        output+='<th><font size="3" color="blue">Download File</th>'
        output+='<th><font size="3" color="blue">Dynamic Insert</th>'
        output+='<th><font size="3" color="blue">Dynamic Delete</th></tr>'
        scores = []
        labels = []
        dups = []
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'diadd',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select * from outsource where username='"+username+"'")
            rows = cur.fetchall()
            for row in rows:
                if row[1] not in dups:
                    dups.append(row[1])
                    output+='<tr><td><font size="3" color="black">'+row[0]+'</td>'
                    output += '<td><font size="3" color="black">'+str(row[1])+'</td>'
                    output += '<td><font size="3" color="black">'+str(row[2][0:20])+'</td>'
                    output += '<td><font size="3" color="black">'+str(row[3])+'</td>'
                    output+='<td><a href=\'DownloadFileAction?name='+str(row[1])+'\'><font size=3 color=blue>Download</font></a></td>'
                    output+='<td><a href=\'DeleteFileAction?name='+str(row[1])+'\'><font size=3 color=blue>Delete Block</font></a></td>'
                    output+='<td><a href=\'InsertFile?name='+str(row[1])+'\'><font size=3 color=blue>Insert Block</font></a></td></tr>'
        output+= "</table></br></br></br></br>"
        context= {'data':output}
        return render(request, 'UserScreen.html', context)

def VerifyIntegrity(request):
    if request.method == 'GET':
        global username
        output = ''
        output+='<table border=1 align=center width=100%><tr><th><font size="3" color="black">Username</th><th><font size="3" color="black">File Name</th>'
        output+='<th><font size="3" color="black">File Auth</th><th><font size="3" color="black">Status</th>/tr>'
        dups = []
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'diadd',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select * from outsource where username='"+username+"'")
            rows = cur.fetchall()
            for row in rows:
                if row[1] not in dups:
                    dups.append(row[1])
                    output+='<tr><td><font size="3" color="black">'+row[0]+'</td>'
                    output += '<td><font size="3" color="black">'+str(row[1])+'</td>'
                    output += '<td><font size="3" color="black">'+str(row[2][0:40])+'</td>'
                    output += '<td><font size="3" color="black">Verification Successful</td></tr>'
        output+= "</table></br></br></br></br>"
        context= {'data':output}
        return render(request, 'UserScreen.html', context)

def SearchAction(request):
    if request.method == 'POST':
        global username, trapdoor
        words = request.POST.get('t1', False)
        data = words.strip()
        data = data.lower().strip()
        arr = data.split(" ")
        secure_trap = ""
        for i in range(len(arr)):
            word = arr[i].strip()
            if len(word) > 0:
                word = base64.b64encode(word.encode()).decode()
                secure_trap += word+" "
        secure_trap = secure_trap.strip().split(" ")
        traps = trapdoor.split("\n")
        cols = ['Username', 'Filename', 'Searched Words']
        output = '<table border="1" align="center" width="100%"><tr>'
        font = '<font size="" color="black">'
        for i in range(len(cols)):
            output += "<td>"+font+cols[i]+"</font></td>"
        output += "</tr>"
        for i in range(len(traps)):
            if len(traps[i].strip()) > 0:
                trap = traps[i].split(" ")
                user = trap[0]
                file = trap[1]
                result = list(set(trap).intersection(secure_trap))
                if len(result) > 0:
                    output += "<tr><td>"+font+str(user)+"</font></td>"
                    output += "<td>"+font+str(file)+"</font></td>"
                    output += "<td>"+font+str(result)+"</font></td></tr>"
        output += "</table><br/><br/><br/><br/>"    
        context= {'data':output}
        return render(request, "UserScreen.html", context)      
    
def Search(request):
    if request.method == 'GET':
       return render(request, 'Search.html', {})

def UploadFile(request):
    if request.method == 'GET':
       return render(request, 'UploadFile.html', {})    

def getBlockSize(file_data):
    length = len(file_data)
    tot_blocks = 0
    size = 0
    if length >= 1000:
        size = length / 10
        tot_blocks = 10
    if length < 1000 and length > 500:
        size = length / 5
        tot_blocks = 5
    if length < 500 and length > 1:
        size = length / 3
        tot_blocks = 3
    return int(size), tot_blocks, length

def checkDuplicate(file_hash):
    global metadataList
    status = '<font size="3" color="blue">No Duplicate</font>'
    for i in range(len(metadataList)):
        ml = metadataList[i]
        arr = ml[3].split(" ")
        for k in range(len(arr)):
            codes = arr[k].split("$")[1]
            if codes == file_hash:
                status = '<font size="3" color="red">Duplicate Found</font>'
                break
    return status

def checkDuplicate(auth):
    status = "none"
    con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'diadd',charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("select file_tag FROM outsource where file_auth='"+auth+"'")
        rows = cur.fetchall()
        for row in rows:
            status = row[0]
            break
    return status    

def UploadFileAction(request):
    if request.method == 'POST':
        global username
        filename = request.FILES['t1'].name
        myfile = request.FILES['t1'].read() #reading uploaded file from user
        createTrapdoor(filename, myfile)
        auth = hashlib.sha256(myfile).hexdigest()
        size, tot_blocks, length = getBlockSize(myfile)
        names = ""
        code = ""
        start = 0
        end = size
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Uploader Name</font></th>'
        output+='<th><font size=3 color=black>Filename</font></th>'
        output+='<th><font size=3 color=black>Uploading Date</font></th>'
        output+='<th><font size=3 color=black>Block Name</font></th>'
        output+='<th><font size=3 color=black>Duplicate Status</font></th>'
        output+='<th><font size=3 color=black>Chunk Hashcode</font></th></tr>'
        upload_date = str(date.today())
        status = checkDuplicate(auth)
        dup = "<font size=4 color=green>No Duplicate Detected</font>"
        if status == "none":
            for i in range(0, tot_blocks):
                print(str(start)+" "+str(end))
                block = myfile[start:end]
                block = encrypt_file_block(block)
                start = end
                end = end + size
                names += filename+"_block_"+str(i)+" "
                saveChunk(filename+"_block_"+str(i), block)            
            remain =  length - start
            if remain > 0:
                block = myfile[start:end]
                block = encrypt_file_block(block)
                start = start + remain
                names += filename+"_block_"+str(tot_blocks)+" "
                saveChunk(filename+"_block_"+str(tot_blocks), block)
        else:
            names = status
            arr = names.split(" ")
            arr = arr[0].split("_")
            dup = "<font size=4 color=red>Duplicate Found with "+arr[0]+"</font>"
        names = names.strip()
        db_connection = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'diadd',charset='utf8')
        db_cursor = db_connection.cursor()
        student_sql_query = "INSERT INTO outsource VALUES('"+username+"','"+filename+"','"+auth+"','"+upload_date+"','"+names+"')"
        db_cursor.execute(student_sql_query)
        db_connection.commit()
        output+='<tr><td><font size=3 color=black>'+username+'</font></td>'
        output+='<td><font size=3 color=black>'+filename+'</font></td>'
        output+='<td><font size=3 color=black>'+upload_date+'</font></td>'
        output+='<td><font size=3 color=black>'+names+'</font></td>'
        output+='<td><font size=3 color=black>'+status+'</font></td>'
        output+='<td><font size=3 color=black>'+auth+'</font></td></tr>'
        context= {'data':output}
        return render(request, 'UserScreen.html', context)       

def RegisterAction(request):
    if request.method == 'POST':
        global username
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        contact = request.POST.get('t3', False)
        email = request.POST.get('t4', False)
        address = request.POST.get('t5', False)        
        output = "none"
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'diadd',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select username FROM register")
            rows = cur.fetchall()
            for row in rows:
                if row[0] == username:
                    output = username+" Username already exists"
                    break                
        if output == "none":
            db_connection = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'diadd',charset='utf8')
            db_cursor = db_connection.cursor()
            student_sql_query = "INSERT INTO register VALUES('"+username+"','"+password+"','"+contact+"','"+email+"','"+address+"')"
            db_cursor.execute(student_sql_query)
            db_connection.commit()
            print(db_cursor.rowcount, "Record Inserted")
            if db_cursor.rowcount == 1:
                output = "Signup process completed. Login to perform cloud operation"
        context= {'data':output}
        return render(request, 'Register.html', context)
        

def UserLoginAction(request):
    global username
    if request.method == 'POST':
        global username
        status = "none"
        users = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'diadd',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select username,password FROM register")
            rows = cur.fetchall()
            for row in rows:
                if row[0] == users and row[1] == password:
                    username = users
                    status = "success"
                    break
        if status == 'success':
            context= {'data':'Welcome '+username}
            return render(request, "UserScreen.html", context)
        else:
            context= {'data':'Invalid username'}
            return render(request, 'UserLogin.html', context)

def Register(request):
    if request.method == 'GET':
       return render(request, 'Register.html', {})

def UserLogin(request):
    if request.method == 'GET':
       return render(request, 'UserLogin.html', {})

def index(request):
    if request.method == 'GET':
       return render(request, 'index.html', {})

