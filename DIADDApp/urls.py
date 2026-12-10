from django.urls import path

from . import views

urlpatterns = [path("index.html", views.index, name="index"),
	             path("UserLogin.html", views.UserLogin, name="UserLogin"),
		     path("Register.html", views.Register, name="Register"),
		     path("RegisterAction", views.RegisterAction, name="RegisterAction"),
		     path("UserLoginAction", views.UserLoginAction, name="UserLoginAction"),
		     path("UploadFile.html", views.UploadFile, name="UploadFile"),
		     path("UploadFileAction", views.UploadFileAction, name="UploadFileAction"),
		     path("DynamicUpdate", views.DynamicUpdate, name="DynamicUpdate"),
		     path("Graph", views.Graph, name="Graph"),
		     path("Search.html", views.Search, name="Search"),
		     path("SearchAction", views.SearchAction, name="SearchAction"),
		     path("VerifyIntegrity", views.VerifyIntegrity, name="VerifyIntegrity"),
		     path("DownloadFileAction", views.DownloadFileAction, name="DownloadFileAction"),
		     path("DeleteFileAction", views.DeleteFileAction, name="DeleteFileAction"),
		     path("InsertFile", views.InsertFile, name="InsertFile"),
		     path("InsertFileAction", views.InsertFileAction, name="InsertFileAction"),
		     path("DeleteBlock", views.DeleteBlock, name="DeleteBlock"),
		    ]