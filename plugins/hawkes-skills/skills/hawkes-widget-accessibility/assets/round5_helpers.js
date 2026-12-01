/* Round 5 accessibility helpers (2026-10-23), copied from the shipped widgets.
   Paste each one in its own <script> as the widget needs it:
   - hwEnterPart(tab)  : Explore widgets with part tabs (rule 62). Call it on Next part,
                         Back and a chosen tab, in place of focusing the tab.
   - cyuEnterPart()    : multi-part CYUs (rule 62). Call it at the end of goTo(i).
   - hwNoteInFb(show)  : multi-part CYUs with the closing line (rule 64). Call it in
                         render() in place of elNote.hidden = !(...). It MUST be defined
                         BEFORE the widget's own script, because render() runs on load.
   tools/a11y/audit_a11y.py fails the widget when any of these rules is broken. */

/* Round 5 (systematic issue 5): when the PART changes (Next part, Back, or a
   part tab), focus goes into the part's content, so the screen reader reads it:
   the What you found box when the part is finished, otherwise the current step.
   The status message then says only the part's name, once. Replaces round 4,
   which left focus on the tab. */
function hwEnterPart(tab, panel){
  panel = panel || document.getElementById('hx-panel');
  var t = null, pay = document.getElementById('hx-payoff');
  if (pay && !pay.hidden && pay.offsetParent !== null && pay.textContent.trim()) t = pay;
  if (!t && panel){
    var lis = panel.querySelectorAll('#steps > li, ol.steps > li, ol.hx-steps > li, ol[id$="steps"] > li, [id^="hx-step"]');
    for (var i = lis.length - 1; i >= 0; i--){ if (lis[i].offsetParent !== null){ t = lis[i]; break; } }
  }
  if (!t && panel) t = panel.querySelector('h3, h4') || panel;
  if (!t) return;
  if (!t.hasAttribute('tabindex')) t.setAttribute('tabindex', '-1');
  t.focus();
  var lv = document.getElementById('live') || document.querySelector('.sr-only[aria-live]');
  if (lv && tab){
    var nm = (tab.getAttribute('aria-label') || tab.textContent || '').replace(/\s+/g, ' ').replace(/,? *(completed|locked)\b.*$/i, '').replace(/[\u2713\u2714]/g, '').trim();
    lv.textContent = '';
    setTimeout(function(){ lv.textContent = nm.replace(/[.\s]+$/, '') + '.'; }, 80);
  }
}

/* Round 5 (systematic issue 5): choosing a part's tab moves focus into the part,
   as Next part does: to the part heading when it has one, otherwise to the
   question, so the part's content is read. Arrow keys on the tabs only move. */
function cyuEnterPart(){
  var vis = function(e){ return e && e.offsetParent !== null && e.textContent.trim(); };
  var panels = document.querySelectorAll('[role="tabpanel"]'), panel = null;
  for (var k = 0; k < panels.length; k++){ if (vis(panels[k])) { panel = panels[k]; break; } }
  if (!panel) return;
  var c = panel.querySelectorAll('h3, h4, .qhead, .prompt, .stmt'), t = null;
  for (var j = 0; j < c.length; j++){ if (vis(c[j])) { t = c[j]; break; } }
  if (!t) return;
  if (!t.hasAttribute('tabindex')) t.setAttribute('tabindex', '-1');
  t.focus();
}

/* Round 5 (systematic issue 5): the closing line ("Select any tab ...") sits
   INSIDE the last part's feedback box, under the solution, so the solution and
   the final message are one group, read together when the box takes focus. The
   hidden progress line ("All parts answered. ...") stays before it. */
function hwNoteInFb(show){
  var note = document.getElementById('cnote'); if (!note) return;
  var scope = note.closest('[role="tabpanel"]') || note.parentNode;
  note.hidden = true;
  var old = scope.querySelectorAll('.cnote-in');
  for (var k = 0; k < old.length; k++) old[k].parentNode.removeChild(old[k]);
  if (!show) return;
  function place(last){
    var fbs = scope.querySelectorAll('.fb'), fb = null;
    for (var i = fbs.length - 1; i >= 0; i--){
      if (fbs[i].offsetParent !== null && fbs[i].style.display !== 'none' && fbs[i].textContent.trim()) { fb = fbs[i]; break; }
    }
    if (!fb){ if (last) note.hidden = false; else Promise.resolve().then(function(){ place(true); }); return; }
    if (fb.querySelector('.cnote-in')) return;
    var p = document.createElement('p'); p.className = 'cnote cnote-in'; p.innerHTML = note.innerHTML;
    fb.appendChild(p);
    if (!fb.hwNoteObs){
      fb.hwNoteObs = new MutationObserver(function(){
        var c = fb.querySelector('.cnote-in');
        if (c && c !== fb.lastElementChild) fb.appendChild(c);
      });
      fb.hwNoteObs.observe(fb, { childList: true });
    }
  }
  place(false);
}

/* Round 4 (rule 52): the progress line is read at the END of the feedback, before
   the closing line, never from the status message, so nothing is read before the
   result. Call it after render() and before the feedback takes focus. */
function hwProgInFb(fb, msg){
  if (!fb || !msg) return;
  var h = '<span class="sr-only">&nbsp;' + msg + '</span>', note = fb.querySelector('.cnote-in');
  if (note) note.insertAdjacentHTML('beforebegin', h);
  else fb.insertAdjacentHTML('beforeend', h);
}
