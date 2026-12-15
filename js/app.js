/* ===========================================================
   app.js —— 界面渲染、事件绑定、主题/偏好、工具面板
   =========================================================== */
(function () {
  'use strict';

  var BANK, RECORD, PREFS;
  var ui = { paper: 1, index: 0, order: [], view: 'all', mode: 'sequential',
             filters: { subject: 'all', year: 'all', paper: 'all', type: 'all', chapter: 'all' } };

  function $(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html !== undefined) e.innerHTML = html;
    return e;
  }

  /* ---------------- 题库装载 ---------------- */
  function loadBank() {
    var base = window.QUESTION_BANK || { meta: {}, papers: [], questions: [] };
    var imported = window.Storage.loadImportedBank();
    var all = (base.questions || []).slice();
    var papers = (base.papers || []).slice();
    imported.forEach(function (pack) {
      if (!pack || !Array.isArray(pack.questions)) return;
      pack.questions.forEach(function (q) {
        if (!q || !q.id) return;
        // 去重：同 id 以导入为准
        var idx = -1;
        for (var i = 0; i < all.length; i++) if (all[i].id === q.id) { idx = i; break; }
        if (idx >= 0) all[idx] = q; else all.push(q);
      });
      if (pack.papers) pack.papers.forEach(function (p) {
        if (!papers.some(function (x) { return x.id === p.id; })) papers.push(p);
      });
    });
    return { meta: base.meta || {}, papers: papers, questions: all };
  }

  function paperName(no) {
    var p = BANK.papers.filter(function (x) { return x.id === no; })[0];
    return p ? p.name : ('第 ' + no + ' 套卷');
  }
  function paperIds() {
    var s = {};
    BANK.questions.forEach(function (q) { s[q.paper] = 1; });
    return Object.keys(s).map(Number).sort(function (a, b) { return a - b; });
  }

  /* ---------------- 当前题目顺序 ---------------- */
  function refreshOrder(keepIndex) {
    var arr = Quiz.paperQuestions(ui.paper, ui.mode);
    var f = ui.filters;
    arr = arr.filter(function (q) {
      if (f.type && f.type !== 'all' && q.type !== f.type) return false;
      if (f.subject && f.subject !== 'all' && q.subject !== f.subject) return false;
      if (f.year && f.year !== 'all' && String(q.year) !== String(f.year)) return false;
      if (f.chapter && f.chapter !== 'all' && q.chapter !== f.chapter) return false;
      return true;
    });
    ui.order = arr;
    if (!keepIndex) ui.index = 0;
    if (ui.index >= arr.length) ui.index = Math.max(0, arr.length - 1);
  }
  function currentQuestion() { return ui.order[ui.index] || null; }

  /* ---------------- 渲染：顶栏 / 卷头 ---------------- */
  function renderPaperSwitch() {
    var box = $('paperSwitch'); box.innerHTML = '';
    paperIds().forEach(function (no) {
      var b = el('button', 'paper-chip' + (no === ui.paper ? ' active' : ''),
        '第 ' + no + ' 套');
      b.title = paperName(no);
      b.onclick = function () { switchPaper(no); };
      box.appendChild(b);
    });
  }

  function renderHead() {
    $('paperTitle').textContent = paperName(ui.paper);
    var st = Quiz.stats(ui.paper);
    var sc = Quiz.estimate(ui.paper);
    $('paperMeta').textContent = '客观 ' + sc.objectiveMax + ' 分 · 全卷 ' + sc.max + ' 分　|　共 '
      + st.total + ' 题：' + st.objective + ' 道选择、' + st.subjective + ' 道主观';
    $('breadcrumb').textContent = '题库 / 政治真题 / ' + paperName(ui.paper);
    var done = st.answered + st.selfGraded;
    var pct = st.total ? Math.round(done / st.total * 100) : 0;
    $('progressFill').style.width = pct + '%';
    $('progressText').textContent = '已完成 ' + done + ' / ' + st.total + ' 题（' + pct + '%）'
      + '　·　答对 ' + st.correct + ' · 答错 ' + (st.wrong + st.partial) + ' · 未完成 ' + st.unanswered
      + (st.pending ? ' · 待校验 ' + st.pending : '');
  }

  /* ---------------- 渲染：答题卡 ---------------- */
  function renderAnswerCard() {
    var box = $('answerCard'); box.innerHTML = '';
    var arr = Quiz.paperQuestions(ui.paper, 'sequential');
    var cur = currentQuestion();
    arr.forEach(function (q) {
      var st = Quiz.cardStatus(q);
      var b = el('button', 'ac-item' + (st ? ' st-' + st : '') + (cur && cur.id === q.id ? ' current' : ''),
        String(q.no));
      b.title = '第 ' + q.no + ' 题 · ' + q.typeName;
      b.dataset.no = q.no;
      b.onclick = function () { jumpTo(q.id); };
      box.appendChild(b);
    });
    var stt = Quiz.stats(ui.paper);
    $('sideProgress').textContent = (stt.answered + stt.selfGraded) + '/' + stt.total;
    var e = Quiz.estimate(ui.paper);
    $('scoreMini').textContent = '客观得分 ' + e.objective + ' / ' + e.objectiveMax;
  }

  /* ---------------- 渲染：筛选下拉 ---------------- */
  function uniq(key) {
    var s = {}; BANK.questions.forEach(function (q) { if (q[key] != null) s[q[key]] = 1; });
    return Object.keys(s);
  }
  function fillSelect(id, values, labels, allLabel) {
    var sel = $(id); sel.innerHTML = '';
    var o = el('option', '', allLabel); o.value = 'all'; sel.appendChild(o);
    values.forEach(function (v, i) {
      var x = el('option', '', labels ? labels[i] : String(v)); x.value = String(v); sel.appendChild(x);
    });
  }
  function renderFilters() {
    var types = {};
    BANK.questions.forEach(function (q) { types[q.type] = q.typeName; });
    fillSelect('fType', Object.keys(types), Object.keys(types).map(function (k) { return types[k]; }), '全部题型');
    fillSelect('fSubject', uniq('subject'), null, '全部学科');
    fillSelect('fYear', uniq('year').sort(), null, '全部年份');
    fillSelect('fChapter', uniq('chapter'), null, '全部章节');
    var ps = paperIds();
    fillSelect('fPaper', ps, ps.map(function (n) { return '第 ' + n + ' 套'; }), '当前套卷');
    ['fType', 'fSubject', 'fYear', 'fChapter', 'fPaper'].forEach(function (id) {
      $(id).value = ui.filters[id.substring(1).toLowerCase()] || 'all';
    });
  }

  /* ---------------- 渲染：题目 ---------------- */
  function qSourceHtml(q) {
    var s = q.source || {};
    var page = s.question_page;
    var link = page ? 'assets/images/paper_p' + String(page).padStart(2, '0') + '.jpg' : '';
    return '<span class="q-src">来源：' + esc(s.question_pdf || '试卷PDF')
      + (page ? ' 第 ' + page + ' 页' : '')
      + (link ? ' · <a href="' + link + '" target="_blank" rel="noopener">查看原卷页</a>' : '')
      + (s.answer_page ? ' · 解析 P' + s.answer_page : '') + '</span>';
  }

  function optionHtml(q, o, s, graded) {
    var cls = 'opt';
    var mark = '';
    if (s.selected.indexOf(o.key) >= 0) cls += ' selected';
    if (s.excluded.indexOf(o.key) >= 0) cls += ' excluded';
    if (graded && s.submitted) {
      var isAns = (q.answer || []).indexOf(o.key) >= 0;
      var isSel = s.selected.indexOf(o.key) >= 0;
      if (isAns) { cls += ' is-correct'; mark = '<span class="opt-mark">✓</span>'; }
      else if (isSel) { cls += ' is-wrong'; mark = '<span class="opt-mark">✕</span>'; }
    }
    var excluded = s.excluded.indexOf(o.key) >= 0;
    var act = (!s.submitted) ? '<span class="opt-actions">'
      + (excluded
        ? '<button class="mini-btn" data-act="restore" data-key="' + o.key + '">恢复</button>'
        : '<button class="mini-btn" data-act="exclude" data-key="' + o.key + '">排除</button>')
      + '</span>' : '';
    return '<div class="' + cls + '" data-act="select" data-key="' + o.key + '">'
      + '<span class="opt-key">' + o.key + '</span>'
      + '<span class="opt-text">' + esc(o.text) + '</span>' + act + mark + '</div>';
  }

  function analysisHtml(q, s) {
    if (!s.analysisOpen) return '';
    var ans = (q.answer || []).length
      ? '<span class="ana-answer">正确答案：' + q.answer.join('') + '</span>' : '';
    var body = q.analysis || '（本题暂无解析文本）';
    return '<div class="q-analysis"><div class="ana-head">'
      + (q.type === 'single' || q.type === 'multiple' ? '答案解析' : '参考答案') + ans + '</div>'
      + '<div class="ana-body">' + esc(body) + '</div></div>';
  }

  function copyBtnHtml() {
    return '<button type="button" class="copy-btn" data-act="copy" data-tip="复制题目及解析" aria-label="复制题目及解析">'
      + '<svg class="ic-copy" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
      + '<rect x="9" y="9" width="11" height="11" rx="2"></rect>'
      + '<path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>'
      + '</svg>'
      + '<svg class="ic-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
      + '<path d="M5 12.5l4.2 4.2L19 7"></path>'
      + '</svg>'
      + '</button>';
  }

  function cardHtml(q, isFocus) {
    var s = Quiz.state(q.id);
    var graded = Quiz.isGradable(q) && s.submitted;
    var tags = '<span class="q-tag type">' + esc(q.typeName) + '</span>'
      + (q.subject && q.subject !== '待分类' ? '<span class="q-tag">' + esc(q.subject) + '</span>' : '')
      + (q.verified === false ? '<span class="q-tag pending">待校验</span>' : '');
    var verify = q.verified === false
      ? '<div class="verify-note">⚠ 本题答案或题目内容尚未校验，不进行自动判分；请对照原卷页核实。</div>' : '';

    var stem = '<p class="q-stem"><span class="stem-no">' + q.no + '.</span> ' + esc(q.stem) + '</p>';
    var material = q.material
      ? '<div class="q-material"><span class="mat-label">材料</span>' + esc(q.material) + '</div>' : '';

    var body = '';
    if (Quiz.isObjective(q)) {
      body += '<div class="opt-list">' + (q.options || []).map(function (o) {
        return optionHtml(q, o, s, graded);
      }).join('') + '</div>';
    } else {
      body += '<span class="self-label">我的作答（选填，方便与参考答案对照，只保存在本机）</span>'
        + '<textarea class="self-answer" data-act="self" placeholder="在此输入你的作答…">'
        + esc(s.self) + '</textarea>';
    }

    // 操作区
    var acts = '<div class="q-actions">';
    if (Quiz.isObjective(q)) {
      if (!s.submitted) {
        acts += '<button class="btn-primary" data-act="submit">提交答案</button>';
        if (s.excluded.length) acts += '<button class="btn" data-act="clear-ex">恢复全部排除项</button>';
      } else {
        var res = '';
        if (graded) {
          if (s.correct === true) res = '<span class="q-result ok">✓ 回答正确</span>';
          else if (s.partial) res = '<span class="q-result pp">△ 少选，未得全分</span>';
          else res = '<span class="q-result no">✕ 回答错误</span>';
        } else if (q.verified === false) {
          res = '<span class="q-result pp">待校验，未判分</span>';
        }
        acts += res + '<button class="btn" data-act="unsubmit">重新作答</button>';
      }
    } else {
      var opts = [[q.score || 10, '满分'], [(q.score || 10) / 2, '一半'], [0, '零分']];
      var sg = '<span class="self-grade">自评得分：';
      opts.forEach(function (o) {
        sg += '<button class="' + (s.selfScore === o[0] ? 'on' : '')
          + '" data-act="selfscore" data-v="' + o[0] + '">' + o[1] + '</button>';
      });
      sg += '</span>';
      acts += sg;
    }
    acts += '<button class="btn" data-act="analysis">' + (s.analysisOpen ? '收起解析' : '查看解析') + '</button>';
    acts += qSourceHtml(q);
    acts += '</div>';

    return '<article class="q-card' + (isFocus ? ' focused' : '') + (graded ? ' graded' : '')
      + '" id="q-' + q.id + '" data-id="' + q.id + '">'
      + '<div class="q-head"><span class="q-no">' + q.no + '</span>' + tags
      + '<span class="q-score">本题 ' + (q.score || 0) + ' 分</span>'
      + copyBtnHtml() + '</div>'
      + verify + stem + material + body + acts + analysisHtml(q, s) + '</article>';
  }

  function renderQuestions(scrollToFocus) {
    var box = $('questionList');
    var list = (ui.view === 'single')
      ? (currentQuestion() ? [currentQuestion()] : [])
      : ui.order;
    if (!list.length) {
      box.innerHTML = '<div class="q-card" style="text-align:center;color:var(--text-faint)">'
        + '当前筛选条件下没有题目。</div>';
    } else {
      var cur = currentQuestion();
      box.innerHTML = list.map(function (q) {
        return cardHtml(q, ui.view === 'single' || (cur && cur.id === q.id));
      }).join('');
    }
    renderPager();
    if (scrollToFocus) scrollFocused();
  }

  function renderPager() {
    $('pagerInfo').textContent = (ui.order.length ? ui.index + 1 : 0) + ' / ' + ui.order.length;
    $('btnPrev').disabled = ui.index <= 0;
    $('btnNext').disabled = ui.index >= ui.order.length - 1;
  }

  function scrollFocused() {
    var q = currentQuestion(); if (!q) return;
    var node = $('q-' + q.id);
    if (node) node.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  /* ---------------- 渲染：底栏 ---------------- */
  function renderFooter() {
    var st = Quiz.stats(ui.paper), e = Quiz.estimate(ui.paper);
    $('fbScore').textContent = (e.objective + e.subjective) + ' / ' + e.max + ' 分';
    $('fbStat').textContent = '客观已答 ' + st.answered + ' / ' + st.objective
      + ' · 主观已评 ' + st.selfGraded + ' / ' + st.subjective;
  }

  function renderAll(scroll) {
    renderPaperSwitch(); renderHead(); renderAnswerCard();
    renderQuestions(scroll); renderFooter();
  }

  /* ---------------- 行为 ---------------- */
  function switchPaper(no) {
    ui.paper = no; ui.index = 0;
    RECORD.paper = no; Storage.saveRecord(RECORD);
    refreshOrder(false);
    renderAll(false);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function jumpTo(id) {
    var q = Quiz.getById(id); if (!q) return;
    if (q.paper !== ui.paper) switchPaper(q.paper);
    // 若被筛选隐藏，清除筛选
    var pos = ui.order.findIndex(function (x) { return x.id === id; });
    if (pos < 0) {
      clearFilters();
      pos = ui.order.findIndex(function (x) { return x.id === id; });
    }
    if (pos < 0) return;
    ui.index = pos;
    RECORD.current = q.no; Storage.saveRecord(RECORD);
    renderAnswerCard(); renderQuestions(true); renderFooter();
  }

  function go(delta) {
    if (!ui.order.length) return;
    var n = ui.index + delta;
    if (n < 0 || n >= ui.order.length) return;
    ui.index = n;
    var q = currentQuestion(); RECORD.current = q.no; Storage.saveRecord(RECORD);
    if (ui.view === 'single') renderAnswerCard();
    renderQuestions(ui.view === 'all'); renderFooter();
  }

  function clearFilters() {
    ui.filters = { subject: 'all', year: 'all', paper: 'all', type: 'all', chapter: 'all' };
    ['fType', 'fSubject', 'fYear', 'fChapter', 'fPaper'].forEach(function (id) { $(id).value = 'all'; });
  }

  /* ---------------- 一键复制题目及解析 ---------------- */
  var copyToastTimer = null;

  function showCopyToast(msg, isWarn) {
    var t = $('copyToast'); if (!t) return;
    t.textContent = msg;
    t.className = 'copy-toast show' + (isWarn ? ' warn' : '');
    clearTimeout(copyToastTimer);
    copyToastTimer = setTimeout(function () { t.className = 'copy-toast'; }, 1800);
  }

  function markCopied(btn) {
    if (!btn) return;
    btn.classList.add('copied');
    btn.setAttribute('data-tip', '复制成功');
    clearTimeout(btn._copyTimer);
    btn._copyTimer = setTimeout(function () {
      btn.classList.remove('copied');
      btn.setAttribute('data-tip', '复制题目及解析');
    }, 1800);
  }

  /** 备用方案：textarea + execCommand('copy')，兼容 file:// 离线环境与旧浏览器 */
  function legacyCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.top = '0';
    ta.style.left = '-9999px';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    var ok = false;
    try {
      ta.focus();
      ta.select();
      ta.setSelectionRange(0, text.length);
      ok = document.execCommand('copy');
    } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }

  /** 最后的兜底：弹窗展示全文并自动选中，用户按 Ctrl+C 手动复制 */
  function showCopyFallback(text) {
    $('modalBody').innerHTML =
      '<p class="copy-fb-tip">当前浏览器限制了自动写入剪贴板，请按 <b>Ctrl+C</b>（macOS 为 <b>⌘+C</b>）复制下方内容：</p>'
      + '<textarea class="copy-fb-text" id="copyFbText" readonly></textarea>';
    var ta = $('copyFbText');
    ta.value = text;
    var head = document.querySelector('#modal .modal-head span');
    if (head) head.textContent = '手动复制题目及解析';
    $('modalMask').hidden = false;
    setTimeout(function () { ta.focus(); ta.select(); }, 30);
    showCopyToast('自动复制失败，请手动复制', true);
  }

  function copyToClipboard(text, done) {
    function fallback() {
      if (legacyCopy(text)) { done(true); return; }
      showCopyFallback(text);
      done(false);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      try {
        navigator.clipboard.writeText(text).then(function () { done(true); }, fallback);
      } catch (e) { fallback(); }
    } else {
      fallback();
    }
  }

  function copyQuestion(id, btn) {
    var q = Quiz.getById(id); if (!q) return;
    var p = BANK.papers.filter(function (x) { return x.id === q.paper; })[0];
    var title = (p && p.name) || q.paperName || ('第 ' + q.paper + ' 套卷');
    var text = Quiz.formatCopy(q, title);
    copyToClipboard(text, function (ok) {
      if (ok) { markCopied(btn); showCopyToast('复制成功'); }
    });
  }

  function handleAction(act, key, card, value, ev, trigger) {
    var id = card.dataset.id;
    switch (act) {
      case 'copy':
        ev.stopPropagation();
        copyQuestion(id, trigger || card.querySelector('.copy-btn'));
        return;
      case 'select':   Quiz.toggle(id, key); break;
      case 'exclude':  Quiz.exclude(id, key); ev.stopPropagation(); break;
      case 'restore':  Quiz.restore(id, key); ev.stopPropagation(); break;
      case 'clear-ex': Quiz.clearExcluded(id); break;
      case 'submit':  Quiz.submit(id); break;
      case 'unsubmit': Quiz.unsubmit(id); break;
      case 'analysis':
        var s = Quiz.state(id); Quiz.setAnalysisOpen(id, !s.analysisOpen); break;
      case 'selfscore': Quiz.setSelfScore(id, Number(value)); break;
      default: return;
    }
    renderHead(); renderAnswerCard(); renderQuestions(false); renderFooter();
  }

  /* ---------------- 主题 / 字号 ---------------- */
  function applyTheme(t) {
    document.documentElement.dataset.theme = t;
    $('themeIcon').textContent = t === 'dark' ? '☀️' : '🌙';
    PREFS.theme = t; Storage.savePrefs(PREFS);
  }
  var FONTS = ['normal', 'small', 'large', 'xlarge'];
  var FONT_LABELS = { normal: '标准', small: '小', large: '大', xlarge: '特大' };
  function applyFont(f) {
    document.documentElement.dataset.font = f;
    $('fontTip').textContent = '当前字号：' + (FONT_LABELS[f] || '标准');
    PREFS.font = f; Storage.savePrefs(PREFS);
  }
  function cycleFont() {
    var i = FONTS.indexOf(PREFS.font || 'normal');
    applyFont(FONTS[(i + 1) % FONTS.length]);
  }

  /* ---------------- 估分弹窗 ---------------- */
  function showEstimate() {
    var e = Quiz.estimate(ui.paper), st = Quiz.stats(ui.paper);
    var head = document.querySelector('#modal .modal-head span');
    if (head) head.textContent = '本次卷面估分';
    $('modalBody').innerHTML =
      '<div class="score-big">' + (e.objective + e.subjective) + '<small> / ' + e.max + ' 分</small></div>'
      + '<div class="score-cap">做完选择题、给主观题打完分后可查看本次卷面得分</div>'
      + '<div class="score-rows">'
      + row('客观题得分', e.objective + ' / ' + e.objectiveMax + ' 分')
      + row('主观题自评', e.subjective + ' / ' + e.subjectiveMax + ' 分')
      + row('答对 / 答错 / 未完成', st.correct + ' / ' + (st.wrong + st.partial) + ' / ' + st.unanswered)
      + row('主观题已自评', st.selfGraded + ' / ' + st.subjective)
      + (st.pending ? row('待校验（不判分）', st.pending + ' 题') : '')
      + '</div>'
      + '<p class="tip" style="margin-top:14px">估分会同步标记答错的客观题状态；主观题得分来自你的自评。</p>';
    $('modalMask').hidden = false;
  }
  function row(k, v) { return '<div class="score-row"><span>' + k + '</span><b>' + v + '</b></div>'; }

  /* ---------------- 导入 / 导出 ---------------- */
  function download(name, text) {
    var blob = new Blob([text], { type: 'application/json;charset=utf-8' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }
  function showBankInfo() {
    var n = Storage.loadImportedBank().length;
    $('bankInfo').textContent = '内置题库 ' + (BANK.questions.length) + ' 题，'
      + BANK.papers.length + ' 套试卷；已导入 ' + n + ' 个题库文件（'
      + (window.QUESTION_BANK.meta && window.QUESTION_BANK.meta.generated
          ? '生成于 ' + window.QUESTION_BANK.meta.generated : '') + '）。';
  }

  /* ---------------- 事件绑定 ---------------- */
  function bind() {
    $('questionList').addEventListener('click', function (ev) {
      var card = ev.target.closest('.q-card'); if (!card) return;
      var t = ev.target.closest('[data-act]');
      if (!t) return;
      if (t.dataset.act === 'self') return;
      handleAction(t.dataset.act, t.dataset.key, card, t.dataset.v, ev, t);
    });
    $('questionList').addEventListener('input', function (ev) {
      if (ev.target.dataset.act === 'self') {
        var card = ev.target.closest('.q-card');
        if (card) Quiz.setSelf(card.dataset.id, ev.target.value);
      }
    });
    // 记录点击聚焦（用于答题卡高亮）
    $('questionList').addEventListener('click', function (ev) {
      var card = ev.target.closest('.q-card'); if (!card) return;
      var pos = ui.order.findIndex(function (x) { return x.id === card.dataset.id; });
      if (pos >= 0 && pos !== ui.index) {
        ui.index = pos; renderAnswerCard(); renderPager();
      }
    });

    $('btnPrev').onclick = function () { go(-1); };
    $('btnNext').onclick = function () { go(1); };
    $('btnTheme').onclick = $('btnTheme2').onclick = function () {
      applyTheme(PREFS.theme === 'dark' ? 'light' : 'dark');
    };
    $('btnFont').onclick = $('btnFont2').onclick = cycleFont;

    document.querySelectorAll('.view-tab').forEach(function (b) {
      b.onclick = function () {
        ui.view = b.dataset.view;
        document.querySelectorAll('.view-tab').forEach(function (x) { x.classList.toggle('active', x === b); });
        PREFS.view = ui.view; Storage.savePrefs(PREFS);
        renderQuestions(true);
      };
    });
    document.querySelectorAll('.mode-btn').forEach(function (b) {
      b.onclick = function () {
        ui.mode = b.dataset.mode;
        document.querySelectorAll('.mode-btn').forEach(function (x) { x.classList.toggle('active', x === b); });
        PREFS.mode = ui.mode; Storage.savePrefs(PREFS);
        refreshOrder(false); renderQuestions(true);
      };
    });

    ['fType', 'fSubject', 'fYear', 'fChapter', 'fPaper'].forEach(function (id) {
      $(id).onchange = function () {
        var key = id.substring(1).toLowerCase();
        ui.filters[key] = this.value;
        if (key === 'paper' && this.value !== 'all') { switchPaper(Number(this.value)); return; }
        refreshOrder(false); renderQuestions(true);
      };
    });
    $('btnClearFilter').onclick = function () { clearFilters(); refreshOrder(false); renderQuestions(true); };

    $('btnTools').onclick = function () { $('drawer').hidden = false; $('drawerMask').hidden = false; showBankInfo(); };
    function closeDrawer() { $('drawer').hidden = true; $('drawerMask').hidden = true; }
    $('btnCloseDrawer').onclick = $('drawerMask').onclick = closeDrawer;
    $('btnCloseModal').onclick = function () { $('modalMask').hidden = true; };
    $('modalMask').onclick = function (e) { if (e.target === this) this.hidden = true; };
    $('btnEstimate').onclick = showEstimate;

    $('btnExport').onclick = function () {
      download('考研刷题-学习记录-' + new Date().toISOString().slice(0, 10) + '.json', Storage.exportRecord());
    };
    $('btnImport').onclick = function () { $('fileRecord').click(); };
    $('fileRecord').onchange = function () {
      var f = this.files[0]; if (!f) return;
      var r = new FileReader();
      r.onload = function () {
        try { RECORD = Storage.importRecord(r.result); Quiz.init(BANK, RECORD);
          ui.paper = RECORD.paper || 1; refreshOrder(false); renderAll(false);
          alert('学习记录导入成功'); closeDrawer();
        } catch (e) { alert('导入失败：' + e.message); }
      };
      r.readAsText(f, 'utf-8'); this.value = '';
    };
    $('btnResetPaper').onclick = function () {
      if (!confirm('确定重置「' + paperName(ui.paper) + '」的全部答题记录？此操作不可撤销。')) return;
      Storage.resetPaper(RECORD, ui.paper); renderAll(false); closeDrawer();
    };
    $('btnImportBank').onclick = function () { $('fileBank').click(); };
    $('fileBank').onchange = function () {
      var files = Array.prototype.slice.call(this.files); if (!files.length) return;
      var left = files.length, packs = Storage.loadImportedBank();
      files.forEach(function (f) {
        var r = new FileReader();
        r.onload = function () {
          try {
            var d = JSON.parse(r.result);
            var pack = d.questions ? d : { questions: (Array.isArray(d) ? d : []), papers: [] };
            if (!Array.isArray(pack.questions) || !pack.questions.length) throw new Error('缺少 questions 数组');
            pack.sourceFile = f.name; packs.push(pack);
          } catch (e) { alert('题库文件「' + f.name + '」导入失败：' + e.message); }
          if (--left === 0) {
            Storage.saveImportedBank(packs);
            BANK = loadBank(); Quiz.init(BANK, RECORD);
            renderFilters(); refreshOrder(false); renderAll(false); showBankInfo();
            alert('题库导入完成，共加载 ' + BANK.questions.length + ' 题');
            closeDrawer();
          }
        };
        r.readAsText(f, 'utf-8');
      });
      this.value = '';
    };
    $('btnClearBank').onclick = function () {
      if (!confirm('确定清除全部已导入的题库文件？（内置题库保留）')) return;
      Storage.clearImportedBank(); BANK = loadBank(); Quiz.init(BANK, RECORD);
      renderFilters(); refreshOrder(false); renderAll(false); showBankInfo(); closeDrawer();
    };

    // 搜索
    $('btnSearch').onclick = function () {
      var s = $('searchbar'); s.hidden = !s.hidden;
      if (!s.hidden) $('searchInput').focus();
    };
    $('searchInput').addEventListener('input', function () {
      var kw = this.value, box = $('searchResults');
      if (!kw.trim()) { box.innerHTML = ''; return; }
      var rs = Quiz.search(kw).slice(0, 40);
      box.innerHTML = rs.length ? rs.map(function (q) {
        return '<div class="search-item" data-id="' + q.id + '"><span class="si-tag">'
          + '第' + q.paper + '套 ' + q.no + '题</span><span class="si-text">'
          + esc((q.stem || '').slice(0, 90)) + '…</span></div>';
      }).join('') : '<div class="search-empty">没有匹配的题目</div>';
    });
    $('searchResults').onclick = function (e) {
      var it = e.target.closest('.search-item'); if (!it) return;
      jumpTo(it.dataset.id);
      $('searchResults').innerHTML = ''; $('searchbar').hidden = true; $('searchInput').value = '';
    };
    $('searchInput').addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        var first = $('searchResults').querySelector('.search-item');
        if (first) first.click();
      } else if (e.key === 'Escape') { $('searchbar').hidden = true; }
    });
    $('brandHome').onclick = function () { switchPaper(paperIds()[0] || 1); };

    // 键盘快捷键
    document.addEventListener('keydown', function (e) {
      var tag = (e.target.tagName || '').toLowerCase();
      if (tag === 'input' || tag === 'textarea' || tag === 'select') return;
      var k = e.key;
      if (k === 'ArrowUp') { e.preventDefault(); go(-1); }
      else if (k === 'ArrowDown') { e.preventDefault(); go(1); }
      else if (k === 'ArrowLeft') { var ids = paperIds(), i = ids.indexOf(ui.paper); if (i > 0) switchPaper(ids[i - 1]); }
      else if (k === 'ArrowRight') { var ids2 = paperIds(), j = ids2.indexOf(ui.paper); if (j < ids2.length - 1) switchPaper(ids2[j + 1]); }
      else if (k === '/') { e.preventDefault(); $('btnSearch').click(); }
      else if (k === 'Enter') {
        var q = currentQuestion();
        if (q && Quiz.isGradable(q) && !Quiz.state(q.id).submitted) {
          handleAction('submit', null, { dataset: { id: q.id } }, null, e);
        }
      } else if (k === ' ') {
        var q2 = currentQuestion();
        if (q2) { e.preventDefault(); handleAction('analysis', null, { dataset: { id: q2.id } }, null, e); }
      } else if (/^[a-dA-D]$/.test(k)) {
        var q3 = currentQuestion();
        if (q3 && Quiz.isObjective(q3)) handleAction('select', k.toUpperCase(), { dataset: { id: q3.id } }, null, e);
      } else if (k === 'Escape') {
        $('modalMask').hidden = true; $('drawer').hidden = true; $('drawerMask').hidden = true;
        $('searchbar').hidden = true;
      }
    });
  }

  /* ---------------- 启动 ---------------- */
  function init() {
    BANK = loadBank();
    RECORD = Storage.loadRecord();
    PREFS = Storage.loadPrefs();
    Quiz.init(BANK, RECORD);

    var ids = paperIds();
    ui.paper = RECORD.paper && ids.indexOf(RECORD.paper) >= 0 ? RECORD.paper : (ids[0] || 1);
    ui.view = PREFS.view || 'all';
    ui.mode = PREFS.mode || 'sequential';
    applyTheme(PREFS.theme || 'light');
    applyFont(PREFS.font || 'normal');
    document.querySelectorAll('.view-tab').forEach(function (b) { b.classList.toggle('active', b.dataset.view === ui.view); });
    document.querySelectorAll('.mode-btn').forEach(function (b) { b.classList.toggle('active', b.dataset.mode === ui.mode); });

    renderFilters();
    refreshOrder(false);
    bind();
    renderAll(false);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
