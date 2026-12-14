@echo off
rem DNL Studios - lends a front-end folder to the Engine page in Claude's browser pane. Close the window to stop.
rem Drag a front-end folder onto this file, or just double-click it for the newest one in Downloads.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0engine-helper.ps1" %*
