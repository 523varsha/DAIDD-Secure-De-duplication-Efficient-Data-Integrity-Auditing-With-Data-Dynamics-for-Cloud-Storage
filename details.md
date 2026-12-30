# DIADD: Secure Deduplication and Efficient Data Integrity Auditing With Data Dynamics for Cloud Storage

## 1. Project Overview

**DIADD** is a Python/Django web application demonstrating **secure cloud storage with file-level deduplication, Paillier homomorphic encryption, keyword trapdoor search, dynamic block-level updates (insert/delete), integrity auditing visualization, and computation overhead graphing**.

- **Framework:** Django (generated with Django 2.0)
- **Python Version:** Python 3.7 (per compiled `.pyc` bytecode in `__pycache__`)
- **Cryptography:** Paillier Partial/Additive Homomorphic Encryption (`phe.paillier`), SHA-256 (`hashlib`), Base64 encoding (`base64`)
- **Database:** MySQL (`diadd` database via `pymysql`), alongside an unused default SQLite configuration in `DIADD/settings.py`
- **Visualization:** Matplotlib & NumPy

---

## 2. Directory Structure

```text
DIADD_SecureDedup/
├── DIADD/                          # Django project configuration package
│   ├── __init__.py
│   ├── settings.py                 # Django settings, installed apps, SQLite config
│   ├── urls.py                     # Root URL router (admin/ and DIADDApp)
│   └── wsgi.py                     # WSGI entry point
├── DIADDApp/                       # Core application package
│   ├── migrations/
│   │   └── __init__.py
│   ├── static/
│   │   ├── default.css             # Application stylesheet
│   │   ├── trapdoor.txt            # Stored Base64 keyword trapdoors per user/file
│   │   ├── bigdata.txt             # Sample text file in static/
│   │   ├── requirements.txt        # Copy of requirements in static/
│   │   ├── images/
│   │   │   ├── back.jpg            # Page background image
│   │   │   └── tra.jpg             # Header banner image
│   │   └── files/                  # Encrypted pickled file chunks & sample files
│   │       ├── <filename>_block_<n>
│   │       ├── fish_dataset.txt
│   │       ├── requirements.txt
│   │       └── TEST.txt
│   ├── templates/                  # Django HTML templates
│   │   ├── index.html              # Home / project abstract page
│   │   ├── Register.html           # New cloud user signup page
│   │   ├── UserLogin.html          # Cloud user login page
│   │   ├── UserScreen.html         # Authenticated dashboard & output/chart view
│   │   ├── UploadFile.html         # File upload page
│   │   ├── InsertFile.html         # Dynamic block insertion page
│   │   └── Search.html             # Secured keyword search page
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py                     # DiaddappConfig
│   ├── models.py                   # Empty (raw pymysql queries are used instead)
│   ├── tests.py
│   ├── urls.py                     # App-level URL routes
│   └── views.py                    # All request handlers, crypto, DB, and plotting logic
├── keys/
│   └── fhe.pckl                    # Pickled [public_key, private_key] Paillier keypair
├── Bigdata.txt                     # Sample data file
├── COUNT THE DIGITS.txt            # Sample data file
├── TEST.txt                        # Sample data file
├── database.txt                    # MySQL schema creation script
├── db.sqlite3                      # Empty (0-byte) SQLite file
├── manage.py                       # Django management CLI script
├── requirements.txt                # Python dependencies list
├── runServer.bat                   # Windows batch script to start the Django server
└── SCREENS.docx                    # Document containing application screenshots
```

---

## 3. Architecture & Technology Stack

| Layer | Implementation | Details |
| :--- | :--- | :--- |
| **Web Framework** | Django | Handles routing (`DIADD/urls.py`, `DIADDApp/urls.py`), template rendering, and multipart file uploads. |
| **Frontend** | Django Templates + Vanilla JS + CSS | Custom HTML templates styled with `DIADDApp/static/default.css` and client-side form validation in JS. |
| **Database** | MySQL via `pymysql` | Connects directly to `127.0.0.1:3306` (`user='root'`, `password='root'`, `database='diadd'`). |
| **Encryption** | `phe` (Paillier Cryptosystem) | Encrypts/decrypts raw file chunks as big-endian integers using keys stored in `keys/fhe.pckl`. |
| **Deduplication** | `hashlib.sha256` | Computes a SHA-256 hex digest (`file_auth`) of the uploaded file to detect identical files before storing blocks. |
| **Searchable Index** | Base64 Trapdoors | Tokenizes uploaded text files and stores Base64-encoded lowercase words in `DIADDApp/static/trapdoor.txt`. |
| **Charting** | `matplotlib` + `numpy` | Generates a PNG comparison line chart ("Existing" vs "DIADD" overhead) embedded as Base64 in HTML. |

---

## 4. Database Schema

Defined in `database.txt` for MySQL (`diadd` database):

### `register` Table
Stores registered cloud users.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `username` | `varchar(30)` | `PRIMARY KEY` | Unique user identifier |
| `password` | `varchar(30)` | — | User password |
| `contact` | `varchar(12)` | — | Numeric contact number |
| `email` | `varchar(30)` | — | Email address |
| `address` | `varchar(40)` | — | User physical/mailing address |

### `outsource` Table
Stores outsourced file metadata, SHA-256 authenticators, and space-delimited block references.

| Column | Type | Description |
| :--- | :--- | :--- |
| `username` | `varchar(50)` | Owner/uploader username |
| `filename` | `varchar(50)` | Original uploaded filename |
| `file_auth` | `varchar(1000)` | SHA-256 hex digest of the uploaded file content |
| `upload_date` | `varchar(30)` | Date string (`YYYY-MM-DD` via `date.today()`) |
| `file_tag` | `varchar(1000)` | Space-separated block filenames (e.g., `file.txt_block_0 file.txt_block_1 ...`) |

> **Note:** `DIADD/settings.py` configures Django's default ORM database as SQLite (`db.sqlite3`), and `DIADDApp/models.py` defines no ORM models. All application data is read/written directly to MySQL via `pymysql`.

---

## 5. URL Routing & Endpoints

Root routing in `DIADD/urls.py` forwards `''` to `DIADDApp.urls` (and maps `/admin/` to Django Admin). `DIADDApp/urls.py` defines the following routes:

| URL Path | View Function | HTTP Method | Template / Output | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `/index.html` | `index` | `GET` | `index.html` | Landing page with project abstract |
| `/Register.html` | `Register` | `GET` | `Register.html` | User signup form |
| `/RegisterAction` | `RegisterAction` | `POST` | `Register.html` | Checks duplicate username and inserts into `register` |
| `/UserLogin.html` | `UserLogin` | `GET` | `UserLogin.html` | User login form |
| `/UserLoginAction` | `UserLoginAction` | `POST` | `UserScreen.html` / `UserLogin.html` | Authenticates user against `register` and sets global `username` |
| `/UploadFile.html` | `UploadFile` | `GET` | `UploadFile.html` | File upload form |
| `/UploadFileAction` | `UploadFileAction` | `POST` | `UserScreen.html` | Creates trapdoor, checks deduplication, chunks & encrypts file, saves metadata |
| `/DynamicUpdate` | `DynamicUpdate` | `GET` | `UserScreen.html` | Lists user's uploaded files with Download, Delete Block, and Insert Block links |
| `/DownloadFileAction` | `DownloadFileAction` | `GET` | Binary attachment | Decrypts and reassembles file blocks for download (`?name=<filename>`) |
| `/InsertFile` | `InsertFile` | `GET` | `InsertFile.html` | Form to upload a new block for an existing file (`?name=<filename>`) |
| `/InsertFileAction` | `InsertFileAction` | `POST` | `UserScreen.html` | Encrypts new block, inserts `outsource` row, records `computation_time` |
| `/DeleteFileAction` | `DeleteFileAction` | `GET` | `UserScreen.html` | Lists individual blocks of a file with Delete Block links (`?name=<filename>`) |
| `/DeleteBlock` | `DeleteBlock` | `GET` | `UserScreen.html` | Deletes block file from disk and removes it from `file_tag` (`?name=<block>&file=<filename>`) |
| `/VerifyIntegrity` | `VerifyIntegrity` | `GET` | `UserScreen.html` | Displays user's files, truncated `file_auth`, and verification status |
| `/Search.html` | `Search` | `GET` | `Search.html` | Keyword search form |
| `/SearchAction` | `SearchAction` | `POST` | `UserScreen.html` | Matches Base64-encoded search keywords against `trapdoor.txt` |
| `/Graph` | `Graph` | `GET` | `UserScreen.html` | Renders Base64 Matplotlib chart comparing Existing vs. DIADD overhead |

---

## 6. Detailed Workflow & Core Functions (`DIADDApp/views.py`)

### 6.1 Key Generation & Homomorphic Encryption
- **`generateKeys()`**: Executed at module load (`public_key, private_key = generateKeys()`). If `keys/fhe.pckl` exists, it unpickles `[public_key, private_key]`; otherwise, it calls `phe.paillier.generate_paillier_keypair()` and pickles the pair to `keys/fhe.pckl`.
- **`encrypt_file_block(block)`**: Converts raw chunk bytes into a big-endian integer (`int.from_bytes(block, byteorder='big')`) and encrypts it with `public_key.encrypt(block_int)`.
- **`decryptBlock(block)`**: Decrypts a Paillier `EncryptedNumber` via `private_key.decrypt(block)` and converts the resulting integer back to raw bytes using `(decrypted.bit_length() + 7) // 8` bytes in big-endian order.
- **`saveChunk(name, block)`**: Pickles the encrypted block object to `DIADDApp/static/files/<name>`.

### 6.2 File Chunking & Upload with Deduplication
1. **`createTrapdoor(filename, file_data)`**: Decodes uploaded bytes as UTF-8 text, lowercases and strips whitespace, splits by `" "`, Base64-encodes each non-empty token, appends `"<username> <filename> <encoded_tokens>\n"` to the global `trapdoor` buffer, and writes it to `DIADDApp/static/trapdoor.txt`.
2. **Authenticator Generation**: Computes `auth = hashlib.sha256(myfile).hexdigest()`.
3. **Chunk Sizing (`getBlockSize(file_data)`)**:
   - `length >= 1000` bytes: 10 blocks (`size = int(length / 10)`)
   - `500 < length < 1000` bytes: 5 blocks (`size = int(length / 5)`)
   - `1 < length < 500` bytes: 3 blocks (`size = int(length / 3)`)
   - Any trailing remainder bytes (`length - start > 0`) are written as an additional block (`<filename>_block_<tot_blocks>`).
4. **Deduplication (`checkDuplicate(auth)`)**:
   - Queries `SELECT file_tag FROM outsource WHERE file_auth='<auth>'`.
   - **No duplicate (`"none"`)**: Slices `myfile` into chunks, encrypts each chunk with Paillier, saves each as `DIADDApp/static/files/<filename>_block_<i>`, and stores the space-separated block names in `file_tag`.
   - **Duplicate found**: Skips encrypting and writing new chunk files, reuses the existing `file_tag` block names, and inserts a new metadata row into `outsource` pointing to the existing stored blocks.
5. **Response**: Inserts `(username, filename, auth, upload_date, names)` into `outsource` and renders an HTML summary table in `UserScreen.html`.

### 6.3 Dynamic Data Operations & Download
- **List Files (`DynamicUpdate`)**: Queries `outsource` for the current `username`, deduplicates filenames in-memory, and renders a table showing `Username`, `File Name`, first 20 chars of `File Auth`, `Upload Date`, and action links (`DownloadFileAction`, `DeleteFileAction`, `InsertFile`).
- **Download (`DownloadFileAction`)**: Queries all `file_tag` strings for `(username, filename)`, splits each by `" "`, unpickles and decrypts each chunk from `DIADDApp/static/files/`, writes the reassembled plaintext to `DIADDApp/static/<name>`, and returns it as an HTTP file download (`application/force-download`).
- **Dynamic Insert (`InsertFile` -> `InsertFileAction`)**:
  - Reads the newly uploaded block file (`t2`), encrypts it with `encrypt_file_block`, and saves it to `DIADDApp/static/files/<block_name>`.
  - Copies `file_auth` from the existing `outsource` record for `(username, filename)` and inserts a new row into `outsource` with `file_tag = <block_name>`.
  - Measures elapsed DB/save time (`total = end - start`) and appends 10 synthetic data points `[i+1, existing, propose]` to `computation_time` (`propose` in `[total/3, total]`, `existing` in `[total/2, total*2]`).
- **Dynamic Delete (`DeleteFileAction` -> `DeleteBlock`)**:
  - `DeleteFileAction` lists each block name from `file_tag` with a `DeleteBlock` link.
  - `DeleteBlock` deletes `DIADDApp/static/files/<block>` from disk and updates `outsource.file_tag` to remove that block name.

### 6.4 Integrity Auditing, Secured Search & Overhead Graph
- **Integrity Auditing (`VerifyIntegrity`)**: Queries `outsource` for the current `username`, deduplicates by filename, and displays `Username`, `File Name`, first 40 characters of `File Auth`, and status `Verification Successful`.
- **Secured Keyword Search (`SearchAction`)**: Splits user query keywords on `" "`, lowercases and Base64-encodes each keyword, and intersects them against each line in `DIADDApp/static/trapdoor.txt` loaded at startup (`loadTrapdoor()`). Displays matching `(Username, Filename, Searched Words)` rows.
- **Overhead Graph (`Graph`)**: Reads `computation_time` (populated during `InsertFileAction`), plots `Existing` vs `DIADD` overhead time against `Number of Request` (1–10) using Matplotlib, and embeds the Base64 PNG in `UserScreen.html`.

---

## 7. Setup & Running the Project

1. **Database Setup (MySQL)**:
   - Ensure MySQL is running on `127.0.0.1:3306` with user `root` and password `root` (or update the `pymysql.connect(...)` calls in `DIADDApp/views.py`).
   - Execute the SQL statements in `database.txt` to create the `diadd` database and the `register` and `outsource` tables.
2. **Python Environment**:
   - Install dependencies listed in `requirements.txt` (including Django, `pymysql`, `phe`, `matplotlib`, `numpy`).
3. **Start the Server**:
   - Run `runServer.bat` or execute `python manage.py runserver` from `DIADD_SecureDedup/`.
4. **Access the Application**:
   - Open `http://127.0.0.1:8000/index.html` in a browser (note: there is no `""` root URL pattern; `/index.html` is the entry route).

---

## 8. Implementation Notes & Observed Behaviors

- **Session Handling**: `views.py` tracks the active user in a module-level `global username` variable rather than `request.session`, so state is shared across requests in the same server process and resets on restart.
- **SQL & Auth Practices**: Queries use string concatenation rather than parameterized placeholders, and passwords are stored in plain text in the `register` table.
- **Duplicate `checkDuplicate` Definition**: `views.py` defines `checkDuplicate(file_hash)` (lines 385–396) and immediately redefines `checkDuplicate(auth)` (lines 398–408); Python uses the second MySQL-backed definition.
- **Upload Table Column Display**: In `UploadFileAction`, a formatted `dup` message is created, but the rendered table outputs `status` (either `"none"` or the matched `file_tag` string) in the `Duplicate Status` column.
- **Dynamic Update Table Headers**: In `DynamicUpdate`, the table header labels columns as `Dynamic Insert` then `Dynamic Delete`, while the row links are ordered `DeleteFileAction` (`Delete Block`) then `InsertFile` (`Insert Block`).
- **Auditing Logic**: `VerifyIntegrity` renders `Verification Successful` directly from the database rows without re-reading or re-hashing the encrypted block files on disk.
- **Trapdoor Decoding**: `createTrapdoor` calls `file_data.decode()` assuming uploaded files are valid UTF-8 text; binary files will raise a `UnicodeDecodeError`.
- **Chunk Size Edge Cases**: `getBlockSize` checks `length >= 1000`, `500 < length < 1000`, and `1 < length < 500`, leaving exact lengths `500`, `1`, and `0` with `size=0, tot_blocks=0` (handled by the remainder block if `length > 0`).
- **Graph Availability**: `Graph` relies on `computation_time`, which is populated only when `InsertFileAction` runs during the current server process.
