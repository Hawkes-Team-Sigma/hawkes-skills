export const meta = {
  name: 'qb-multireview-walk',
  description: 'Nine independent reviewers (eleven for a thread) walk a set of Hawkes QB questions, then one merger writes a single conflict-free fix list',
  whenToUse: 'After prep_walk.py and decided_list.py have filled the walk folder (see hawkes-qb-multireview-walk SKILL.md)',
  phases: [
    { title: 'Review', detail: 'eight independent reviewers; tags runs after the student so it can use the effort record' },
    { title: 'Merge', detail: 'one merger: verify, dedupe, resolve conflicts, cross-check every fix against all checklists' },
  ],
}
// args: { dir: walk folder (absolute), label: e.g. "BEG4 lesson 7.1", count: number of questions,
//         book: e.g. "BEG3 chapter 7 section 7.1 (BEG4 edition map for 7.1)", skill: absolute path of this skill folder,
//         mode: "thread" for a TH folder (adds the arc and guides lanes; student reads in lesson order) }
const A = args || {}
if (!A.dir || !A.skill) throw new Error('args.dir and args.skill are required')
const DIR = A.dir, SK = A.skill, LABEL = A.label || 'the questions', N = A.count || 'the', BOOK = A.book || 'the book section the questions belong to'
const BRIEF = `${DIR}\\COMMON_BRIEF.md`
const ROLES_FILE = `${SK}\\references\\ROLES.md`
const MERGER_FILE = `${SK}\\references\\MERGER.md`
const THREAD = A.mode === 'thread'
const KEYS = ['student', 'math', 'platform', 'voice', 'sme', 'grading', 'book', 'adversary'].concat(THREAD ? ['arc', 'guides'] : [])
const TOTAL = KEYS.length + 1  // + tags

const REVIEW = { type: 'object', properties: {
  role: { type: 'string' }, checklist_rules: { type: 'number' },
  findings_must: { type: 'number' }, findings_should: { type: 'number' }, findings_nit: { type: 'number' },
  checklist_md: { type: 'string', description: 'the whole checklist_<role>.md' },
  findings_md: { type: 'string', description: 'the whole findings_<role>.md, including Dropped, Cross-lane notes, What I could not check (and the Student effort record for the student)' } },
  required: ['role', 'checklist_rules', 'findings_must', 'findings_should', 'findings_nit', 'checklist_md', 'findings_md'] }

const reviewPrompt = (key, extra) =>
`You are the "${key}" reviewer in a multi-reviewer walk of ${N} Hawkes QB questions (${LABEL})${THREAD ? ', a real-data thread read in lesson order' : ''}.
1. Read the common brief and follow it exactly: ${BRIEF}
2. Read your role in ${ROLES_FILE} (section "## ${key}") and the lane-ownership table at its top. Book section: ${BOOK}.
3. Phase A: write your checklist (every rule for your role, QUOTED with file + section, numbered), then review every question and every version.
${extra || ''}
Return the checklist and the findings as text in checklist_md and findings_md (do not try to write report files; the orchestrator saves them). Never edit question files.`

phase('Review')
const STUDENT_THREAD = THREAD ? 'Thread mode: work the questions in the order of thread/ORDER.md as one investigation. Also record, per question, whether it stands on its own when Learn shows it out of order (Learn shuffles practice questions 4 onward), and where the story stops making sense to you.' : ''
const studentP = agent(reviewPrompt('student', STUDENT_THREAD), { label: 'student', phase: 'Review', schema: REVIEW })
const VOICE = `Also read every passage in ${DIR}\\voice\\packet_*.md and end findings_md with the "## Voice scan" part your role describes (a READ line that covers every passage, then one CHANGE line per passage to change).`
const others = KEYS.filter(k => k !== 'student').map(k => agent(reviewPrompt(k, k === 'voice' ? VOICE : ''), { label: k, phase: 'Review', schema: REVIEW }))
const tagsP = studentP.then(s => agent(reviewPrompt('tags',
  `The student reviewer's "Student effort record" (use it for the LOD check; it is the student's own run, independent of you):\n${s ? (s.findings_md.split(/Student effort record/i)[1] || '(no record returned)').slice(0, 12000) : '(student reviewer failed)'}`),
  { label: 'tags', phase: 'Review', schema: REVIEW }))
const reviews = (await Promise.all([studentP, ...others, tagsP])).filter(Boolean)
const missing = KEYS.concat(['tags']).filter(k => !reviews.find(r => r.role === k))
log(`${reviews.length}/${TOTAL} reviewers returned` + (missing.length ? `; MISSING: ${missing.join(', ')}` : '') + ': ' +
    reviews.map(r => `${r.role} ${r.findings_must}M/${r.findings_should}S/${r.findings_nit}N`).join(', '))

phase('Merge')
const bundle = reviews.map(r => `\n\n######## REVIEWER: ${r.role}\n### checklist_${r.role}.md\n${r.checklist_md}\n### findings_${r.role}.md\n${r.findings_md}`).join('')
const merged = await agent(
`You are the merger in a multi-reviewer walk of ${N} Hawkes QB questions (${LABEL}). Read the common brief (${BRIEF}) and follow ${MERGER_FILE} exactly.
${THREAD ? 'Thread mode: also follow MERGER.md item 9 (lesson order, guide lines each fix carries to).' : ''}
${missing.length ? 'These reviewers did not return (say so at the top of the report): ' + missing.join(', ') : 'All ' + TOTAL + ' reviewers returned.'}
The reviewers' checklists and findings follow. Return the full report as markdown in 'markdown', the items in 'items', and a short plain summary in 'summary'. Do not write files; never edit question files.
${bundle}`,
  { label: 'merger', phase: 'Merge', schema: { type: 'object', properties: {
    markdown: { type: 'string' }, summary: { type: 'string' },
    items: { type: 'array', items: { type: 'object', properties: {
      id: { type: 'string' }, question: { type: 'string' }, part: { type: 'string' }, screen: { type: 'string' }, versions: { type: 'string' },
      before: { type: 'string' }, after: { type: 'string' }, rules: { type: 'string' }, reviewers: { type: 'string' }, severity: { type: 'string' },
      grading_changes: { type: 'boolean' }, decision_for_hala: { type: 'boolean' }, recommendation: { type: 'string' } },
      required: ['id', 'question', 'part', 'before', 'after', 'rules', 'reviewers', 'severity', 'grading_changes', 'decision_for_hala'] } } },
    required: ['markdown', 'items', 'summary'] } })
return { reviewers: reviews.map(r => ({ role: r.role, must: r.findings_must, should: r.findings_should, nit: r.findings_nit, rules: r.checklist_rules })), missing, merged_summary: merged && merged.summary }
