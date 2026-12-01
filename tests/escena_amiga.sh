#!/bin/sh
# La orden Escena (tools/escena.dash) en FS-UAE: convierte las escenas de los ejemplos y de la plantilla, y lo que
# escribe tiene que ser lo mismo que el .dash del repositorio (el que sale de tools/escena.py). Prueba también que
# una escena mala acaba con 10 y dice qué pasa. Por los dos caminos de Dash (GCC=1: --gcc).
#
#   tests/escena_amiga.sh DASH_DIR
#
# Necesita DASH_KICKSTART. Acaba con "escena_amiga: bien" o con los fallos.
dash=$(cd "$1" && pwd)
aqui=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
opt=""
[ -n "$GCC" ] && opt="--gcc"
cp -r "${DASH_EMU_SYS:-$HOME/.cache/dash-emu/sys31}" "$tmp/sys"
mkdir -p "$tmp/sys/Prueba"
(cd "$aqui/tools" && "$dash/dash" $opt escena.dash -o "$tmp/sys/Prueba/Escena") >"$tmp/c.txt" 2>&1 || { cat "$tmp/c.txt"; echo "FALLO: no compila"; exit 1; }
rm -rf "$aqui/tools/build"
cp "$aqui/api/fragua.json" "$tmp/sys/Prueba/fragua.json"
lista=""
for d in examples/plataformas plantilla/plataformas examples/moto; do
    n=$(echo "$d" | tr / _)
    mkdir -p "$tmp/sys/Prueba/$n"
    cp "$aqui/$d"/*.escena "$tmp/sys/Prueba/$n/"
    lista="$lista DH0:Prueba/$n/#?.escena"
done
printf '{"fragua": 1, "name": "X", "root": {"type": "Sprit2D", "name": "S"}}' > "$tmp/sys/Prueba/mala.escena"
cat > "$tmp/prueba.dash" <<DASH
Main
    for d in ["examples_plataformas", "plantilla_plataformas", "examples_moto"]
        var fs: [String] = []
        n = dir_read("DH0:Prueba/" + d)
        i = 0
        while i < n
            fs.push(dir_entry_name(i))
            i = i + 1
        end
        for f in fs
            if str_ends(f, ".escena")
                r = run_capture("DH0:Prueba/Escena DH0:Prueba/" + d + "/" + f, 0)
                if run_rc() != 0
                    Print "FALLO: " + d + "/" + f + ": " + r
                end
            end
        end
    end
    r = run_capture("DH0:Prueba/Escena CHECK DH0:Prueba/mala.escena", 0)
    Print "mala: #{run_rc()} " + r
end
DASH
sal=$(cd "$dash" && python3 tools/emu_run.py --timeout 200 --system "$tmp/sys" --keep "$tmp/disco" "$tmp/prueba.dash" 2>&1)
echo "$sal" | tail -15
fallos=0
echo "$sal" | grep -q "FALLO" && fallos=$((fallos + 1))
echo "$sal" | grep -q "mala: 10 escena: DH0:Prueba/mala.escena, nodo S: el tipo 'Sprit2D' no existe" || { echo "FALLO: la escena mala"; fallos=$((fallos + 1)); }
for d in examples/plataformas plantilla/plataformas examples/moto; do
    n=$(echo "$d" | tr / _)
    for e in "$aqui/$d"/*.escena; do
        b=$(basename "$e" .escena)
        if cmp -s "$aqui/$d/$b.dash" "$tmp/disco/Prueba/$n/$b.dash"; then
            echo "bien: $d/$b"
        else
            echo "FALLO: $d/$b.dash no es igual"
            diff "$aqui/$d/$b.dash" "$tmp/disco/Prueba/$n/$b.dash" | head -20
            fallos=$((fallos + 1))
        fi
    done
done
[ $fallos = 0 ] && echo "escena_amiga: bien" || echo "escena_amiga: $fallos fallos"
