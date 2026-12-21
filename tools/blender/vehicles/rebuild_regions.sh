#!/bin/bash
# [vehicles plan V3, 21 Dec 2026] re-export only the vehicles of every region kit (tools/blender/vehicles/regional.py), spliced into the kits as they are; then their backs (tools/qc/two_sided.py)
cd "${BIKEFREE_ROOT:-$(dirname "$0")/../../..}"
PY=${BLENDER_PY:-python3.11}
names() { python3 -c "import re,sys; s=open('tools/blender/vehicles/regional.py').read(); b=s[s.index(\"    '$1': {\"):]; b=b[:b.index('\n    },')]; print('|'.join(re.findall(r\"^        '(\w+)': \", b, re.M)))"; }
run() { local mod=$1 file=$2 pre=$3; local n; n=$(names $mod); [ -z "$n" ] && return; echo "== $mod ($pre: $n)"; (BIKEFREE_ONLY="($pre)_($n)" $PY tools/blender/$file 2>&1 | grep -E "^  kit|Error|Traceback|line [0-9]" | cut -c1-200); }
run espana espana/espana.py es
run alpen alpen/alpen.py al
run aotearoa aotearoa/aotearoa.py nz
run austral austral/austral.py pt
run colombia colombia/colombia.py co
run ellada ellada/ellada.py gr
run icone icone/icone.py "ha|wu|sn"
run kaap kaap/kaap.py za
run maghreb maghreb/maghreb.py ma
run norge norge/norge.py no
run southern southern/southern.py au
run andes andes/andes.py an
run salar andes/salar.py an
run ascenso ascenso/ascenso.py as
run italia italia/italia.py it
run france france/france.py fr
echo ALLDONE
