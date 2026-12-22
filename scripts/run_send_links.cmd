@echo off
cd /d "%~dp0"
"C:\Users\Dayyan Saleem\AppData\Local\Programs\Python\Python312\python.exe" send_links.py --send >> ..\leads\send_links.log 2>&1
