@echo off
rem DNL Studios - lends the Captain Squawk maths and front-end folders to the Engine page in Claude's browser pane. Close the windows to stop.
start "DNL Engine helper - Captain Squawk maths" powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0engine-helper.ps1" "D:\Slot\Downloads\CaptainSquawk-math-v1"
start "DNL Engine helper - Captain Squawk front end" powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0engine-helper.ps1" "D:\Slot\Downloads\CaptainSquawk-frontend-v1"
