#!/bin/bash
# Runs a Unity job without opening the window: src/unity/unity.sh SelfPlay|Android|Windows
cd "$(dirname "$0")/SpaceFarm" && mkdir -p Logs
T=(); [ "$1" = Android ] && T=(-buildTarget Android) || T=(-buildTarget StandaloneWindows64)
"/c/Program Files/Unity/Hub/Editor/6000.7.1f1/Editor/Unity.exe" -batchmode -quit -projectPath "$(pwd -W)" "${T[@]}" -executeMethod "SpaceFarm.Editing.GameBuilder.$1" -logFile "Logs/$1.log"
code=$?
grep -hE "error CS|Shader error|^(SCENE|CHARACTER|BUILD)|Exception:|No valid Unity|license.*(fail|error)" "Logs/$1.log" | sort -u | head -40
exit $code
