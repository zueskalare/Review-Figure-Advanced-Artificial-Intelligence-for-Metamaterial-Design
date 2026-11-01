"""Insert Keynote equations into a figure bridge and save it as a Keynote file.

usage: python build/keynote_equations.py figN_items/figureN_native.pptx figN_items/figureN_equations.json PREVIEW_DIR
       python build/keynote_equations.py measure 'f(x)' '\\phi' ...   (default sizes, as JSON, for EQ_DEFAULT)

The bridge (.pptx from native_bridge.py) is opened in Keynote and saved at once as figureN_native.key next
to it, so Keynote keeps that name and autosaves there (an unsaved converted document is otherwise renamed and
autosaved into the iCloud Keynote folder). Every entry of the equations file (latex, x, y, w, h in slide
points, written by the notebook's slide cell) is typed into Insert > Equation..., then moved to (x, y) and
scaled to height h (Keynote keeps the proportions and rounds sizes to whole points). The document is saved,
exported as a preview PNG, and left open with all objects selected, ready to copy onto the figure slide.
Only the bridge document is touched; it is addressed by its id, its window by name.
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

INSERT = r'''
on run argv
    set docId to item 1 of argv
    set winName to item 2 of argv
    set latex to item 3 of argv
    set x to (item 4 of argv) as real
    set y to (item 5 of argv) as real
    set h to (item 6 of argv) as real
    tell application "Keynote" to activate
    tell application "System Events" to tell process "Keynote"
        set frontmost to true
        repeat 25 times
            if exists window winName then exit repeat
            delay 0.2
        end repeat
        repeat with w in (windows whose name starts with "Warnings")
            click (first button of w whose subrole is "AXCloseButton")
            delay 0.3
        end repeat
        perform action "AXRaise" of window winName
        delay 0.3
        if name of window 1 is not winName then return "ABORT front window is " & (name of window 1)
        if exists sheet 1 of window 1 then return "ABORT a sheet is already open"
        click menu item "Equation..." of menu "Insert" of menu bar 1
        repeat 30 times
            try
                if exists sheet 1 of window 1 then exit repeat
            end try
            delay 0.1
        end repeat
        set value of text area 1 of scroll area 1 of splitter group 1 of sheet 1 of window 1 to latex
        set ok to false
        repeat 25 times
            delay 0.2
            try
                if enabled of button "Insert" of sheet 1 of window 1 then
                    set ok to true
                    exit repeat
                end if
            end try
        end repeat
        if not ok then
            click button "Cancel" of sheet 1 of window 1
            return "ABORT LaTeX not accepted"
        end if
        click button "Insert" of sheet 1 of window 1
        delay 0.6
    end tell
    tell application "Keynote"
        set d to document id docId
        set sel to (get selection of d)
        if (count of sel) is not 1 then return "ABORT selection count " & (count of sel)
        set e to item 1 of sel
        set height of e to h
        set position of e to {x, y}
        set p to position of e
        return ((item 1 of p) as string) & "|" & ((item 2 of p) as string) & "|" & ((width of e) as string) & "|" & ((height of e) as string)
    end tell
end run
'''


def osa(script, *args):
    r = subprocess.run(["osascript", "-", *map(str, args)], input=script, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    if r.returncode or out.startswith("ABORT"):
        raise RuntimeError(out)
    return out


def insert(doc_id, name, e, attempts=3):
    """One equation via INSERT; a transient System Events error (-609) is retried after closing an open
    equation sheet and removing an equation that the failed attempt may already have inserted."""
    count = f'tell application "Keynote" to return count of iWork items of slide 1 of document id "{doc_id}"'
    for attempt in range(attempts):
        before = int(osa(count))
        try:
            return osa(INSERT, doc_id, name, e["latex"], round(e["x"]), round(e["y"]), max(1, round(e["h"])))
        except RuntimeError as err:
            if "-609" not in str(err) or attempt == attempts - 1:
                raise
            print(f'  retry {e["key"]} after: {err}')
            time.sleep(1)
            osa(f'''tell application "System Events" to tell process "Keynote"
    try
        if exists sheet 1 of window "{name}" then click button "Cancel" of sheet 1 of window "{name}"
    end try
end tell
return "ok"''')
            if int(osa(count)) > before:
                osa(f'''tell application "Keynote"
    set d to document id "{doc_id}"
    delete (item 1 of (get selection of d))
    return "ok"
end tell''')


def main(pptx, equations, preview):
    pptx, preview = Path(pptx).resolve(), Path(preview).resolve()
    eqs = json.loads(Path(equations).read_text())
    key_file = pptx.with_suffix(".key")
    # a bridge from an earlier run, open in Keynote, is closed; the .key is regenerated from the .pptx
    osa(f'''tell application "Keynote"
    repeat with d in (get documents)
        try
            if POSIX path of ((file of d) as text) is "{key_file}" then close d saving no
        end try
    end repeat
    return "ok"
end tell''')
    if key_file.is_dir():
        shutil.rmtree(key_file)
    elif key_file.exists():
        key_file.unlink()
    doc_id = osa(f'''tell application "Keynote"
    set d to open POSIX file "{pptx}"
    delay 2.5
    save d in POSIX file "{key_file}"
    return id of d
end tell''')
    name = osa(f'tell application "Keynote" to return name of document id "{doc_id}"')
    osa(f'''tell application "Keynote" to activate
tell application "System Events" to tell process "Keynote"
    set frontmost to true
    delay 0.5
    repeat with w in (windows whose name starts with "Warnings")
        click (first button of w whose subrole is "AXCloseButton")
        delay 0.3
    end repeat
end tell
tell application "Keynote" to set current slide of document id "{doc_id}" to slide 1 of document id "{doc_id}"
return "ok"''')
    for e in eqs:
        got = insert(doc_id, name, e)
        x, y, w, h = map(float, got.split("|"))
        flag = "  <- wider than planned" if w > e["w"] + 1.5 else ""
        print(f'{e["key"]:24s} {e["latex"]:22s} at ({x:.0f}, {y:.0f}) {w:.0f}x{h:.0f} '
              f'(planned {e["w"]:.1f}x{e["h"]:.1f}){flag}')
    preview.mkdir(parents=True, exist_ok=True)
    osa(f'''tell application "Keynote"
    set d to document id "{doc_id}"
    save d
    export d to POSIX file "{preview}" as slide images with properties {{image format:PNG, skipped slides:false}}
    set selection of d to (get every iWork item of slide 1 of d)
    return "ok"
end tell''')
    print(f"{len(eqs)} equations inserted; saved {key_file}; preview in {preview}; document left open as {name!r}")


MEASURE = r'''
on run argv
    set docId to item 1 of argv
    set winName to item 2 of argv
    set latex to item 3 of argv
    tell application "Keynote" to activate
    tell application "System Events" to tell process "Keynote"
        set frontmost to true
        repeat 25 times
            if exists window winName then exit repeat
            delay 0.2
        end repeat
        repeat with w in (windows whose name starts with "Warnings")
            click (first button of w whose subrole is "AXCloseButton")
            delay 0.3
        end repeat
        perform action "AXRaise" of window winName
        delay 0.3
        if name of window 1 is not winName then return "ABORT front window is " & (name of window 1)
        if exists sheet 1 of window 1 then return "ABORT a sheet is already open"
        click menu item "Equation..." of menu "Insert" of menu bar 1
        repeat 30 times
            try
                if exists sheet 1 of window 1 then exit repeat
            end try
            delay 0.1
        end repeat
        set value of text area 1 of scroll area 1 of splitter group 1 of sheet 1 of window 1 to latex
        set ok to false
        repeat 25 times
            delay 0.2
            try
                if enabled of button "Insert" of sheet 1 of window 1 then
                    set ok to true
                    exit repeat
                end if
            end try
        end repeat
        if not ok then
            click button "Cancel" of sheet 1 of window 1
            return "ABORT LaTeX not accepted"
        end if
        click button "Insert" of sheet 1 of window 1
        delay 0.6
    end tell
    tell application "Keynote"
        set d to document id docId
        set e to item 1 of (get selection of d)
        set r to ((width of e) as string) & "|" & ((height of e) as string)
        delete e
        return r
    end tell
end run
'''


def measure(latexes):
    """Default size (w, h in pt) of each LaTeX string as Keynote inserts it, measured in a scratch
    document saved inside the project (build/equation_scratch.key) and emptied again."""
    scratch = (Path(__file__).parent / "equation_scratch.key").resolve()
    doc_id = osa(f'''tell application "Keynote"
    repeat with d in (get documents)
        try
            if POSIX path of ((file of d) as text) is "{scratch}" then return id of d
        end try
    end repeat
    set d to make new document with properties {{width:1200, height:800}}
    save d in POSIX file "{scratch}"
    return id of d
end tell''')
    name = osa(f'tell application "Keynote" to return name of document id "{doc_id}"')
    sizes = {}
    for latex in latexes:
        w, h = osa(MEASURE, doc_id, name, latex).split("|")
        sizes[latex] = (int(float(w)), int(float(h)))
    osa(f'tell application "Keynote" to save document id "{doc_id}"')
    return sizes


if __name__ == "__main__":
    if sys.argv[1] == "measure":
        print(json.dumps(measure(sys.argv[2:]), ensure_ascii=False))
    else:
        main(*sys.argv[1:4])
