import html, json, os, re, sys

# Schema-agnostic: finds questions/options/answers by key-name patterns, not fixed paths.
QTEXT = re.compile(r'^(question_?text|question|stem|prompt)$', re.I)
OTEXT = re.compile(r'^(option_?text|answer_?text|choice_?text|option|choice)$', re.I)
WEAK = re.compile(r'^(text|label|value|title)$', re.I)       # only counts inside option-ish context
OPTCTX = re.compile(r'option|choice|answer|alternative', re.I)
FLAGS = ('isanswer', 'iscorrect', 'correct', 'answer')
CORRECT = {'correctanswer', 'correctanswers', 'acceptedanswers', 'correcttext', 'correctresponse', 'correctoption', 'correctoptions', 'correctids', 'answerkey'}
MATCHCTX = re.compile(r'match|pair', re.I)
SKIP = re.compile(r'^(user|student|selected|submitted)', re.I)   # learner's own answers, never the key
LEFT = re.compile(r'left|premise|term|prompt|source|stem', re.I)
RIGHT = re.compile(r'right|response|match|definition|target|answer', re.I)
IDS = ('id', 'optionid', 'answerid', 'choiceid')


def clean_html(raw, joiner='\n'):
    if raw is None or isinstance(raw, (dict, list)):
        return ""
    s = re.sub(r'(?i)<br\s*/?>|</(p|div|li|tr|h\d)>', '\n', str(raw))
    s = html.unescape(re.sub(r'<[^>]*>', '', s))
    return joiner.join(l.strip() for l in s.replace('\xa0', ' ').splitlines() if l.strip())


def norm(k):
    return str(k).lower().replace('_', '')


def find_text(item):
    """First question-text string in a dict, descending dicts only (not lists)."""
    if not isinstance(item, dict):
        return ""
    for k, v in item.items():
        if QTEXT.match(k) and isinstance(v, str) and clean_html(v):
            return clean_html(v)
    for v in item.values():
        if isinstance(v, dict) and (t := find_text(v)):
            return t
    return ""


def find_question_items(doc):
    cands = []  # lists of dicts that look like questions, in document order

    def walk(o):
        if isinstance(o, list):
            d = [x for x in o if isinstance(x, dict)]
            if d and sum(bool(find_text(x)) for x in d) * 2 >= len(d):
                cands.append(d)
            for x in o:
                walk(x)
        elif isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, str) and o.lstrip()[:1] in '[{' and len(o) > 2:  # JSON embedded in a string
            try:
                walk(json.loads(o))
            except ValueError:
                pass
    walk(doc)
    # drop lists fully contained in bigger ones (e.g. correctQuestions / incorrectQuestions)
    kept, seen = [], set()
    for i in sorted(range(len(cands)), key=lambda i: -len(cands[i])):
        keys = {find_text(x) for x in cands[i]}
        if not keys <= seen:
            kept.append(i)
            seen |= keys
    return [x for i in sorted(kept) for x in cands[i]]


def get_options(item):
    out, ids = [], set()

    def go(o, parent=''):
        if isinstance(o, list):
            for x in o:
                go(x, parent)
        elif isinstance(o, dict):
            low = {norm(k): v for k, v in o.items()}
            txt = next((v for k, v in o.items() if OTEXT.match(k) and not isinstance(v, (dict, list))), None)
            if txt is None and (OPTCTX.search(parent) or any(f in low for f in FLAGS)):
                txt = next((v for k, v in o.items() if WEAK.match(k) and not isinstance(v, (dict, list))), None)
            if txt is not None:
                oid = next((str(low[i]) for i in IDS if low.get(i) is not None), None)
                if oid is None or oid not in ids:
                    ids.add(oid)
                    flag = next((low[f] for f in FLAGS if f in low), None)
                    out.append({'id': oid, 'text': clean_html(txt),
                                'flag': flag is True or str(flag).lower() in ('true', '1')})
                return
            for k, v in o.items():
                if not (SKIP.match(k) or MATCHCTX.search(k)):
                    go(v, k)
    go(item)
    return out


def get_pairs(item):
    """Matching questions: ['left -> right', ...] from pair dicts or a {left: right} mapping."""
    out = []

    def sval(o, pat):
        return next((clean_html(v, ' ') for k, v in o.items()
                     if isinstance(v, str) and pat.search(k) and not k.lower().endswith('id') and clean_html(v, ' ')), '')

    def go(o, parent=''):
        if isinstance(o, list):
            for x in o:
                go(x, parent)
        elif isinstance(o, dict):
            if MATCHCTX.search(parent):
                l, r = sval(o, LEFT), sval(o, RIGHT)
                if l and r and l != r:
                    out.append(f"{l} -> {r}")
                    return
                if re.fullmatch(r'(correct_?)?(matches|pairs)', parent, re.I) and o and all(isinstance(v, str) for v in o.values()):
                    out.extend(f"{clean_html(k, ' ')} -> {clean_html(v, ' ')}" for k, v in o.items())
                    return
            for k, v in o.items():
                if not SKIP.match(k):
                    go(v, k)
    go(item)
    return out


def correct_entries(item):
    def find(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if norm(k) in CORRECT and v not in (None, '', [], {}):
                    return v
            for v in o.values():
                if isinstance(v, dict) and (r := find(v)) is not None:
                    return r
    v = find(item)
    if isinstance(v, str) and v.strip()[:1] == '[':
        try:
            v = json.loads(v)
        except ValueError:
            pass
    if v is None:
        return []
    out = []
    for x in v if isinstance(v, list) else [v]:
        if isinstance(x, dict):
            x = next((x[k] for k in x if norm(k) in IDS or OTEXT.match(k) or WEAK.match(k)), None)
        if x is not None:
            out.append(str(x).strip())
    return out


def pick(entry, opts):
    """Match one correct-answer entry to option(s) by id, then by text. Comma lists tolerated."""
    for key in ('id', 'text'):
        hit = [n for n, o in enumerate(opts, 1) if o[key] and o[key].casefold() == (entry if key == 'id' else clean_html(entry, ' ')).casefold()]
        if hit:
            return hit
    parts = [p.strip() for p in entry.split(',')]
    if len(parts) > 1:
        hit = [n for p in parts for n in pick(p, opts) if isinstance(n, int)]
        if hit:
            return hit
    if re.fullmatch(r'[A-Za-z]', entry) and 0 < ord(entry.upper()) - 64 <= len(opts):  # "B" -> 2nd option
        return [ord(entry.upper()) - 64]
    return [entry]  # unmatched (free text etc.): show raw


def get_test_answers(file_path, question_num=None):
    with open(file_path, 'r', encoding='utf-8-sig') as f:
        data = json.load(f)
    if isinstance(data, str):  # double-encoded JSON
        data = json.loads(data)
    results = []
    for idx, item in enumerate(find_question_items(data), 1):
        if question_num is not None and idx != question_num:
            continue
        opts = get_options(item)
        want = correct_entries(item)
        nums = []
        for e in want:
            nums += [n for n in pick(e, opts) if n not in nums]
        if not want:  # fall back to per-option "isAnswer"-style flags
            nums = [n for n, o in enumerate(opts, 1) if o['flag']]
        lines = [f"{n}. {opts[n - 1]['text']}" if isinstance(n, int) else clean_html(n) for n in nums]
        lines += get_pairs(item)
        results.append({"Q-num": idx, "Q-para": find_text(item), "Correct Option": ", ".join(lines),
                        "Correct Options": lines})
        if question_num is not None:
            break
    return results


def selftest():
    import tempfile
    q = lambda t, o, c: {"question": {"questionText": f"<p>{t}</p>", "opts": {"MultipleChoiceOptions": o}}, "correctAnswer": c}
    o = lambda i, t, a=False: {"id": i, "optionText": t, "isAnswer": a}
    cases = {
        "nested+extra": {"data": {"x": {"allQuestions": [q("A &amp; B?", [o("1", "<b>yes</b>"), o("2", "no, really")], ["2"])], "correctQuestions": []}}},
        "str answer": [q("Q", [o("1", "a"), o("2", "b")], "1")],
        "json-str answer": [q("Q", [o("1", "a"), o("2", "b")], '["1","2"]')],
        "flag only": [{"questionText": "Q", "options": [{"id": 1, "text": "a", "correct": False}, {"id": 2, "text": "b", "correct": True}]}],
        "by text": [{"question": "Q", "choices": [{"optionText": "a"}, {"optionText": "b"}], "correct_answer": "b"}],
        "free text": [{"question": {"questionText": "Q"}, "correctAnswer": "42"}],
        "no answer": [{"question": {"questionText": "Q"}}],
        "matching": [{"question": {"questionText": "Q", "MatchingQuestions": [{"id": "m", "leftText": "22", "rightText": "SSH"}]}}],
        "match map": [{"prompt": "Q", "matches": {"FR": "Paris"}, "userMatches": {"FR": "Rome"}}],
        "letter": [{"question": "Q", "options": [{"text": "a"}, {"text": "b"}], "correctAnswer": "B"}],
    }
    want = {"nested+extra": "2. no, really", "str answer": "1. a", "json-str answer": "1. a, 2. b", "flag only": "2. b",
            "by text": "2. b", "free text": "42", "no answer": "", "matching": "22 -> SSH", "match map": "FR -> Paris", "letter": "2. b"}
    for name, doc in cases.items():
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as f:
            json.dump(doc, f)
        r = get_test_answers(f.name)
        os.unlink(f.name)
        assert len(r) == 1 and r[0]["Correct Option"] == want[name], (name, r)
    print("selftest ok")


def main():
    file_name = 'test.json'  
    question_num = None       # e.g. 5 for one question, None for all
    output_file = 'clean_test.json'        # e.g. 'clean_test.json' to also save results, None to skip
    run_selftest = False
    
    if hasattr(sys.stdout, 'reconfigure'):  # Windows console: avoid UnicodeEncodeError
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if run_selftest:
        return selftest()
    here = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()  # online editors have no __file__
    path = file_name if os.path.isabs(file_name) else os.path.join(here, file_name)
    if not os.path.exists(path):
        path = os.path.abspath(file_name)  # fall back to current folder
    try:
        results = get_test_answers(path, question_num)
    except (OSError, ValueError) as e:  # missing file, bad JSON
        return print(f"Error: {path}: {e}")
    if not results:
        return print("Error: no questions found" + (f" (question {question_num} missing)" if question_num else ""))
    print(f"\n{len(results)} question(s) from {os.path.basename(path)}")
    for r in results:
        print(f"\nQuestion: {r['Q-num']}\n\t{r['Q-para']}\nCorrect Option:")
        for line in r["Correct Options"] or ["(none found)"]:
            print("\t", line.replace('\n', '\n\t    '))
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=4, ensure_ascii=False)
        print(f"\nSaved to '{output_file}'")


if __name__ == "__main__":
    main()
