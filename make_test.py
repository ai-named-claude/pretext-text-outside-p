"""Writes test.xml: every kind of element once with bare text (marker bareNAME) and once with <p> (marker paraNAME). Prints the markers."""
import sys
EX = lambda inner, k='exercise': '<%s><statement><p>Statement.</p></statement>%s</%s>' % (k, inner, k)
T = {'statement': lambda x: '<exercise><statement>%s</statement></exercise>' % x,
     'exercise': lambda x: '<exercise>%s</exercise>' % x,
     'hint': lambda x: EX('<hint>%s</hint>' % x), 'answer': lambda x: EX('<answer>%s</answer>' % x), 'solution': lambda x: EX('<solution>%s</solution>' % x),
     'examplesolution': lambda x: EX('<solution>%s</solution>' % x, 'example'),
     'example': lambda x: '<example>%s</example>' % x, 'question': lambda x: '<question>%s</question>' % x,
     'taskstatement': lambda x: '<exercise><task><statement>%s</statement></task></exercise>' % x, 'task': lambda x: '<exercise><task>%s</task></exercise>' % x,
     'tasksolution': lambda x: '<exercise><task><statement><p>Statement.</p></statement><solution>%s</solution></task></exercise>' % x,
     'exerciseintroduction': lambda x: '<exercise><introduction>%s</introduction><task><statement><p>Statement.</p></statement></task></exercise>' % x,
     'exerciseconclusion': lambda x: '<exercise><task><statement><p>Statement.</p></statement></task><conclusion>%s</conclusion></exercise>' % x,
     'proof': lambda x: '<theorem><statement><p>Statement.</p></statement><proof>%s</proof></theorem>' % x, 'theoremstatement': lambda x: '<theorem><statement>%s</statement></theorem>' % x,
     'definitionstatement': lambda x: '<definition><statement>%s</statement></definition>' % x,
     'remark': lambda x: '<remark>%s</remark>' % x, 'note': lambda x: '<note>%s</note>' % x, 'warning': lambda x: '<warning>%s</warning>' % x, 'observation': lambda x: '<observation>%s</observation>' % x,
     'assemblage': lambda x: '<assemblage>%s</assemblage>' % x, 'aside': lambda x: '<aside>%s</aside>' % x, 'blockquote': lambda x: '<blockquote>%s</blockquote>' % x, 'paragraphs': lambda x: '<paragraphs><title>T</title>%s</paragraphs>' % x,
     'activity': lambda x: '<activity>%s</activity>' % x, 'activitystatement': lambda x: '<activity><statement>%s</statement></activity>' % x}
body = ''.join(f('bare%s <m>x</m> tail.' % n) + '\n' + f('<p>para%s <m>x</m> tail.</p>' % n) + '\n' for n, f in T.items())
eg = lambda x, t: '<exercisegroup><%s>%s</%s>%s</exercisegroup>' % (t, x, t, '<exercise><statement><p>Statement.</p></statement></exercise>')
grp = eg('baregroupintroduction tail', 'introduction') + eg('<p>paragroupintroduction tail</p>', 'introduction')
secs = '<section xml:id="s1"><title>One</title>%s<exercises xml:id="e1">%s</exercises></section>' % (body, grp)
secs += '<section xml:id="s2"><title>Two</title><introduction>baresectionintroduction tail</introduction><subsection><title>A</title><p>Text.</p></subsection></section><section xml:id="s3"><title>Three</title><introduction><p>parasectionintroduction tail</p></introduction><subsection><title>A</title><p>Text.</p></subsection></section>'
open(sys.argv[1], 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<pretext><docinfo/><article xml:id="a"><title>Test</title>%s</article></pretext>\n' % secs)
print(' '.join(list(T) + ['groupintroduction', 'sectionintroduction']))
