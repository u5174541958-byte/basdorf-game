#!/bin/bash
# Type check of all scripts with the compiler and the assemblies of the real Unity editor. Runs inside unityci/editor, needs no licence.
E=$(dirname "$(find / -path '*/Data/Managed/UnityEngine/UnityEngine.CoreModule.dll' -not -path '/proc/*' 2>/dev/null | head -1)")/../..
E=$(cd "$E" && pwd);echo "editor data: $E"
CSC=$(find "$E" -name csc.dll | head -1);DOTNET=$(find "$E" -path '*NetCoreRuntime*' -name dotnet -type f | head -1);[ -z "$DOTNET" ] && DOTNET=$(find "$E" -name dotnet -type f | head -1)
echo "compiler: $CSC";echo "runtime: $DOTNET";R=/tmp/refs.rsp;: > $R
echo "-r:\"$(find "$E/NetStandard" -path '*ref*' -name netstandard.dll | head -1)\"" >> $R
for d in $(find "$E/NetStandard" -path '*compat*' -path '*netfx*' -name '*.dll');do echo "-r:\"$d\"" >> $R;done
for d in "$E"/Managed/UnityEngine/*.dll;do case "$(basename "$d")" in UnityEngine.dll|UnityEditor.dll) ;; *) echo "-r:\"$d\"" >> $R;; esac;done
F="-nologo -noconfig -nostdlib+ -target:library -langversion:9.0 -nowarn:1701,1702 -warn:4 -define:UNITY_6000_0_OR_NEWER,UNITY_2022_1_OR_NEWER,UNITY_5_3_OR_NEWER,ENABLE_LEGACY_INPUT_MANAGER"
cd "$1" || exit 2;bad=0
grep -v '/UnityEditor\.' $R > /tmp/game.rsp
echo "== player scripts";"$DOTNET" "$CSC" $F @/tmp/game.rsp -out:/tmp/player.dll Assets/Scripts/*.cs || bad=1
echo "== player scripts, development build";"$DOTNET" "$CSC" $F -define:DEVELOPMENT_BUILD @/tmp/game.rsp -out:/tmp/dev.dll Assets/Scripts/*.cs || bad=1
echo "== scripts in the editor";"$DOTNET" "$CSC" $F -define:UNITY_EDITOR @$R -out:/tmp/Assembly-CSharp.dll Assets/Scripts/*.cs || bad=1
echo "== editor tools";"$DOTNET" "$CSC" $F -define:UNITY_EDITOR @$R -r:/tmp/Assembly-CSharp.dll -out:/tmp/editor.dll Assets/Editor/*.cs || bad=1
[ -n "$2" ] && cp -r "$E/CGIncludes" "$2/CGIncludes" 2>/dev/null;ls "$E" | head -40
[ $bad = 0 ] && echo "RESULT: all scripts compile" || echo "RESULT: errors";exit $bad
