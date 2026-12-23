#!/bin/bash
# run.sh PRETEXT_DIR OUT_DIR
# Converts test.xml with the stylesheets of a PreTeXt checkout to HTML, LaTeX and XSL-FO, and says which texts arrive.
# test.xml has every kind of place twice: with bare text (a word like "barehint") and with a "p" (a word like "parahint").
# Needs xsltproc and Python 3.
here=$(cd "$(dirname "$0")" && pwd); x=$(realpath "$1"); mkdir -p "$2"; cd "$2" || exit 1
names=$(python3 "$here/make_test.py" test.xml)
for k in html latex fo; do
    [ -f "$x/xsl/pretext-$k.xsl" ] || continue
    mkdir -p $k; (cd $k; xsltproc --nonet --xinclude "$x/xsl/pretext-$k.xsl" ../test.xml > main.out 2> ../$k.log; cat main.out *.html > ../$k.all 2>/dev/null)
done
[ -s html.all ] || exit 1
shows() { [ -f "$2.all" ] || { echo -; return; }; grep -qE "\b$1\b" "$2.all" && echo yes || echo LOST; }
printf '%-22s %-15s %-15s %-15s\n' '' HTML LaTeX XSL-FO '' 'bare   p' 'bare   p' 'bare   p'
for n in $names; do
    printf '%-22s' "$n"; for k in html latex fo; do printf ' %-6s %-8s' "$(shows "bare$n" $k)" "$(shows "para$n" $k)"; done; echo
done
for k in html latex fo; do [ -f $k.log ] && echo "$k: $(grep -c "Unstructured content within a \"" $k.log) messages about it"; done
