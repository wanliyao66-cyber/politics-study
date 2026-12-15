/* ===========================================================
   quiz.js —— 答题与判分核心逻辑（与界面无关）
   状态结构：
     { selected:[], excluded:[], submitted:false, correct:null,
       partial:false, self:"", selfScore:null, analysisOpen:false }
   =========================================================== */
(function () {
  'use strict';

  var bank = null, record = null;

  function qid(paper, no) { return 'p' + paper + '-q' + no; }

  function state(id) {
    if (!record.answers[id]) {
      record.answers[id] = {
        selected: [], excluded: [], submitted: false,
        correct: null, partial: false, self: '', selfScore: null, analysisOpen: false
      };
    }
    var s = record.answers[id];
    // 兼容旧数据字段缺失
    if (!Array.isArray(s.selected)) s.selected = [];
    if (!Array.isArray(s.excluded)) s.excluded = [];
    return s;
  }

  function getById(id) {
    if (!bank) return null;
    for (var i = 0; i < bank.questions.length; i++) {
      if (bank.questions[i].id === id) return bank.questions[i];
    }
    return null;
  }

  function isObjective(q) { return q.type === 'single' || q.type === 'multiple'; }
  function isGradable(q) { return isObjective(q) && q.verified !== false; }

  function toggle(id, key) {
    var q = getById(id); if (!q || !isObjective(q)) return null;
    var s = state(id);
    if (s.submitted) return s;                    // 提交后锁定
    var i = s.selected.indexOf(key);
    if (q.type === 'single') {
      s.selected = (i >= 0) ? [] : [key];
    } else {
      if (i >= 0) s.selected.splice(i, 1); else s.selected.push(key);
    }
    // 选择时自动恢复该选项的排除标记
    var e = s.excluded.indexOf(key);
    if (e >= 0 && s.selected.indexOf(key) >= 0) s.excluded.splice(e, 1);
    persist();
    return s;
  }

  function exclude(id, key) {
    var s = state(id);
    if (s.submitted) return s;
    var i = s.selected.indexOf(key); if (i >= 0) s.selected.splice(i, 1);
    if (s.excluded.indexOf(key) < 0) s.excluded.push(key);
    persist(); return s;
  }
  function restore(id, key) {
    var s = state(id);
    var i = s.excluded.indexOf(key); if (i >= 0) s.excluded.splice(i, 1);
    persist(); return s;
  }
  function clearExcluded(id) {
    var s = state(id); s.excluded = []; persist(); return s;
  }

  function setSelf(id, text) { var s = state(id); s.self = text; persist(); return s; }
  function setSelfScore(id, v) { var s = state(id); s.selfScore = v; persist(); return s; }
  function setAnalysisOpen(id, v) { var s = state(id); s.analysisOpen = !!v; persist(); return s; }

  /** 提交并判分。返回 {graded, correct, partial, correctKeys, wrongKeys, reason} */
  function submit(id) {
    var q = getById(id); if (!q) return null;
    var s = state(id);
    if (!isGradable(q)) {
      s.submitted = true; s.correct = null;
      persist();
      return { graded: false, reason: q.verified === false ? 'pending' : 'subjective' };
    }
    var ans = q.answer || [];
    var sel = s.selected.slice().sort();
    var sortedAns = ans.slice().sort();
    var exact = sel.length === sortedAns.length && sel.every(function (v, i) { return v === sortedAns[i]; });
    var allInAnswer = sel.every(function (v) { return sortedAns.indexOf(v) >= 0; });
    var partial = !exact && q.type === 'multiple' && sel.length > 0 && allInAnswer && sel.length < sortedAns.length;

    s.submitted = true;
    s.correct = exact;
    s.partial = !!partial;
    s.analysisOpen = true;
    persist();
    return {
      graded: true, correct: exact, partial: !!partial,
      correctKeys: sortedAns,
      wrongKeys: sel.filter(function (v) { return sortedAns.indexOf(v) < 0; }),
      reason: ''
    };
  }

  /** 撤销提交，重新作答 */
  function unsubmit(id) {
    var s = state(id);
    s.submitted = false; s.correct = null; s.partial = false; s.analysisOpen = false;
    persist(); return s;
  }

  function persist() { if (window.Storage) window.Storage.saveRecord(record); }

  /** 套卷题目（顺序）；随机模式用固定种子打乱，保证刷新后顺序稳定 */
  function paperQuestions(paperNo, mode) {
    var arr = bank.questions.filter(function (q) { return q.paper === paperNo; });
    arr.sort(function (a, b) { return a.no - b.no; });
    if (mode === 'random') {
      var seed = paperNo * 9301 + 49297;
      function rnd() { seed = (seed * 9301 + 49297) % 233280; return seed / 233280; }
      for (var i = arr.length - 1; i > 0; i--) {
        var j = Math.floor(rnd() * (i + 1)); var t = arr[i]; arr[i] = arr[j]; arr[j] = t;
      }
    }
    return arr;
  }

  /** 全库筛选 */
  function filterQuestions(f) {
    return bank.questions.filter(function (q) {
      if (f.paper && f.paper !== 'all' && String(q.paper) !== String(f.paper)) return false;
      if (f.type && f.type !== 'all' && q.type !== f.type) return false;
      if (f.subject && f.subject !== 'all' && q.subject !== f.subject) return false;
      if (f.year && f.year !== 'all' && String(q.year) !== String(f.year)) return false;
      if (f.chapter && f.chapter !== 'all' && q.chapter !== f.chapter) return false;
      return true;
    });
  }

  function search(kw) {
    kw = (kw || '').trim().toLowerCase();
    if (!kw) return [];
    return bank.questions.filter(function (q) {
      var hay = [q.stem, q.material, q.analysis, (q.options || []).map(function (o) { return o.text; }).join(' ')].join(' ');
      return hay.toLowerCase().indexOf(kw) >= 0;
    });
  }

  /**
   * 生成「题目 + 答案 + 完整解析」纯文本。
   * 直接读取结构化题库字段（stem / material / options / answer / analysis / source），
   * 与页面上的解析是否展开、卡片是否显示无关，保证折叠状态下同样复制完整解析。
   */
  function formatCopy(q, paperTitle) {
    if (!q) return '';
    var L = [];
    var title = paperTitle || q.paperName || ('第 ' + q.paper + ' 套卷');
    L.push('【' + title + '】');
    L.push('第' + q.no + '题（' + (q.typeName || (isObjective(q) ? '选择题' : '主观题'))
      + '，' + (q.score || 0) + '分）');
    if (q.material && String(q.material).trim()) {
      L.push('【材料】');
      L.push(String(q.material).trim());
    }
    L.push('【题目】');
    L.push(String(q.stem == null ? '' : q.stem).trim());
    var opts = q.options || [];
    if (opts.length) {
      L.push('【选项】');
      opts.forEach(function (o) {
        L.push((o.key || '') + '. ' + String(o.text == null ? '' : o.text).trim());
      });
    }
    var ans = q.answer || [];
    if (ans.length) {
      L.push('【正确答案】');
      L.push(ans.join(''));
    }
    var ana = q.analysis == null ? '' : String(q.analysis).trim();
    if (isObjective(q)) {
      L.push('【答案解析】');
      L.push(ana || '（题库暂无解析内容）');
    } else {
      L.push('【参考答案】');
      L.push(ana || '（题库暂无参考答案）');
    }
    var s = q.source || {};
    var src = [];
    if (s.question_pdf) {
      src.push('试卷：' + s.question_pdf + (s.question_page ? ' 第 ' + s.question_page + ' 页' : ''));
    }
    if (s.answer_pdf) {
      src.push('解析：' + s.answer_pdf + (s.answer_page ? ' 第 ' + s.answer_page + ' 页' : ''));
    }
    if (src.length) {
      L.push('【来源】');
      L.push(src.join('\n'));
    }
    return L.join('\n');
  }

  /** 答题卡状态分类 */
  function cardStatus(q) {
    var s = record.answers[q.id];
    if (!s) return q.verified === false ? 'pending' : '';
    if (q.verified === false) return 'pending';
    if (!isObjective(q)) {
      if (s.selfScore !== null && s.selfScore !== undefined) return 'self';
      return s.self && s.self.trim() ? 'done' : '';
    }
    if (!s.submitted) return s.selected.length ? 'done' : '';
    if (s.correct === true) return 'correct';
    if (s.partial) return 'partial';
    return 'wrong';
  }

  function stats(paperNo) {
    var arr = paperQuestions(paperNo, 'sequential');
    var st = { total: arr.length, objective: 0, subjective: 0, answered: 0, correct: 0,
               wrong: 0, partial: 0, unanswered: 0, pending: 0, selfGraded: 0 };
    arr.forEach(function (q) {
      var s = record.answers[q.id];
      if (isObjective(q)) {
        st.objective++;
        if (q.verified === false) { st.pending++; return; }
        if (s && s.submitted) {
          st.answered++;
          if (s.correct === true) st.correct++;
          else if (s.partial) st.partial++;
          else st.wrong++;
        } else st.unanswered++;
      } else {
        st.subjective++;
        if (s && s.selfScore !== null && s.selfScore !== undefined) st.selfGraded++;
      }
    });
    return st;
  }

  /** 估分：客观题按分值自动计分，主观题取用户自评 */
  function estimate(paperNo) {
    var arr = paperQuestions(paperNo, 'sequential');
    var r = { objective: 0, objectiveMax: 0, subjective: 0, subjectiveMax: 0,
              total: 0, max: 0, wrongIds: [] };
    arr.forEach(function (q) {
      var s = record.answers[q.id];
      if (isObjective(q)) {
        r.objectiveMax += q.score || 0;
        if (s && s.submitted && s.correct === true) r.objective += q.score || 0;
        else if (s && s.submitted && s.correct === false) r.wrongIds.push(q.id);
      } else {
        r.subjectiveMax += q.score || 0;
        if (s && typeof s.selfScore === 'number') r.subjective += s.selfScore;
      }
    });
    r.total = r.objective + r.subjective;
    r.max = r.objectiveMax + r.subjectiveMax;
    return r;
  }

  window.Quiz = {
    init: function (b, r) { bank = b; record = r; },
    qid: qid, state: state, getById: getById,
    isObjective: isObjective, isGradable: isGradable,
    toggle: toggle, exclude: exclude, restore: restore, clearExcluded: clearExcluded,
    setSelf: setSelf, setSelfScore: setSelfScore, setAnalysisOpen: setAnalysisOpen,
    submit: submit, unsubmit: unsubmit,
    paperQuestions: paperQuestions, filterQuestions: filterQuestions, search: search,
    formatCopy: formatCopy,
    cardStatus: cardStatus, stats: stats, estimate: estimate
  };
})();
