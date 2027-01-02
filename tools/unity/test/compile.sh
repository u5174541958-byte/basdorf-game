#!/bin/bash
E=${UNITY_DATA:?path to Editor/Data of Unity 6000.0.62f1};cd "$(dirname "$0")/../../..";CSC=$(find $E -name csc.dll | head -1);R=/tmp/refs.rsp;: > $R
echo "-r:\"$(find "$E/NetStandard" -path '*ref*' -name netstandard.dll | head -1)\"" >> $R
for d in $(find "$E/NetStandard" -path '*compat*' -path '*netfx*' -name '*.dll');do echo "-r:\"$d\"" >> $R;done
for d in "$E"/Managed/UnityEngine/*.dll;do case "$(basename "$d")" in UnityEngine.dll|UnityEditor.dll) ;; *) echo "-r:\"$d\"" >> $R;; esac;done
F="-nologo -noconfig -nostdlib+ -target:library -langversion:9.0 -nowarn:1701,1702,0649,0414 -warn:4 -define:UNITY_6000_0_OR_NEWER,UNITY_2022_1_OR_NEWER,UNITY_5_3_OR_NEWER,ENABLE_LEGACY_INPUT_MANAGER,UNITY_STANDALONE_WIN"
grep -v '/UnityEditor\.' $R > /tmp/game.rsp;bad=0
echo "== player";dotnet $CSC $F @/tmp/game.rsp -out:/tmp/player.dll Assets/Basdorf/Scripts/*.cs || bad=1
echo "== editor";dotnet $CSC $F -define:UNITY_EDITOR,UNITY_EDITOR_WIN @$R -out:/tmp/Assembly-CSharp.dll Assets/Basdorf/Scripts/*.cs || bad=1
echo "== editor tools";dotnet $CSC $F -define:UNITY_EDITOR,UNITY_EDITOR_WIN @$R -r:/tmp/Assembly-CSharp.dll -out:/tmp/editor.dll Assets/Basdorf/Editor/*.cs || bad=1
[ $bad = 0 ] && echo "RESULT: ok" || echo "RESULT: errors"
