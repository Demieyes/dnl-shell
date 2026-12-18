@echo off
rem DNL Studios - lends the Snowball Brawl maths, front-end and Engine media folders to the Engine page in Claude's browser pane. Close the windows to stop.
start "DNL Engine helper - Snowball Brawl maths" powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0engine-helper.ps1" "D:\Slot\Downloads\SnowballBrawl-math-v1"
start "DNL Engine helper - Snowball Brawl front end" powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0engine-helper.ps1" "D:\Slot\Downloads\SnowballBrawl-frontend-v1"
start "DNL Engine helper - Snowball Brawl media" powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0engine-helper.ps1" "D:\Slot\Downloads\SnowballBrawl-media"
