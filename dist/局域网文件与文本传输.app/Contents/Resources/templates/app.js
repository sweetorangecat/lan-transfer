(function() {
  function run() {
    var base = window.location.origin;

    function setStatus(el, msg, ok) {
      el.textContent = msg;
      el.className = 'status ' + (ok ? 'ok' : 'err');
    }

    document.getElementById('uploadBtn').onclick = async function() {
      var input = document.getElementById('fileInput');
      var status = document.getElementById('uploadStatus');
      var progressArea = document.getElementById('progressArea');
      var progressBar = document.getElementById('progressBar');
      var progressText = document.getElementById('progressText');
      if (!input.files || !input.files.length) { setStatus(status, '请先选择文件', false); return; }
      var files = Array.from(input.files);
      var total = files.length;
      progressArea.classList.add('active');
      progressBar.style.width = '0%';
      var done = 0;
      var errors = [];
      for (var i = 0; i < files.length; i++) {
        var file = files[i];
        progressText.textContent = '正在上传 (' + (i + 1) + '/' + total + '): ' + file.name;
        try {
          await new Promise(function(resolve) {
            var fd = new FormData();
            fd.append('file', file);
            var xhr = new XMLHttpRequest();
            xhr.upload.addEventListener('progress', function(e) {
              if (e.lengthComputable) {
                progressBar.style.width = ((done + e.loaded / e.total) / total * 100).toFixed(1) + '%';
              }
            });
            xhr.addEventListener('load', function() {
              if (xhr.status >= 200 && xhr.status < 300) {
                try {
                  var j = JSON.parse(xhr.responseText);
                  if (j.ok) { done += 1; resolve(); return; }
                  errors.push(file.name + ': ' + (j.error || '失败'));
                } catch (_) { errors.push(file.name + ': 响应解析失败'); }
              } else { errors.push(file.name + ': HTTP ' + xhr.status); }
              resolve();
            });
            xhr.addEventListener('error', function() { errors.push(file.name + ': 网络错误'); resolve(); });
            xhr.open('POST', base + '/upload');
            xhr.send(fd);
          });
        } catch (e) { errors.push(file.name + ': ' + e.message); }
        progressBar.style.width = ((i + 1) / total * 100).toFixed(1) + '%';
      }
      progressArea.classList.remove('active');
      progressBar.style.width = '0%';
      if (errors.length === 0) {
        setStatus(status, '全部上传成功，共 ' + total + ' 个文件', true);
        input.value = '';
        loadFiles();
      } else {
        setStatus(status, '上传完成：成功 ' + (total - errors.length) + '，失败 ' + errors.length, false);
        loadFiles();
      }
    };

    document.getElementById('sendTextBtn').onclick = async function() {
      var text = document.getElementById('textInput').value.trim();
      var status = document.getElementById('textStatus');
      if (!text) { setStatus(status, '请输入文本', false); return; }
      try {
        var r = await fetch(base + '/text', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ text: text })
        });
        var j = await r.json();
        if (j.ok) { setStatus(status, '发送成功', true); document.getElementById('textInput').value = ''; loadText(); }
        else setStatus(status, j.error || '发送失败', false);
      } catch (e) { setStatus(status, '网络错误: ' + e.message, false); }
    };

    function escapeHtml(s) {
      var div = document.createElement('div');
      div.textContent = s;
      return div.innerHTML;
    }

    async function loadFiles() {
      var list = document.getElementById('fileList');
      try {
        var r = await fetch(base + '/files');
        var j = await r.json();
        list.innerHTML = (j.files || []).map(function(f) {
          var size = f.size >= 1024 ? (f.size / 1024).toFixed(1) + ' KB' : f.size + ' B';
          var thumb = f.is_image
            ? '<img class="file-thumb" src="' + base + '/preview/' + encodeURIComponent(f.name) + '" alt="">'
            : '<div class="file-default" aria-hidden="true">&#128196;</div>';
          return '<li>' + thumb + '<span style="flex:1;min-width:0"><a href="' + base + '/download/' + encodeURIComponent(f.name) + '" download>' + escapeHtml(f.name) + '</a> <span class="status">' + size + '</span></span></li>';
        }).join('') || '<li>暂无文件</li>';
      } catch (e) { list.innerHTML = '<li>加载失败</li>'; }
    }

    async function loadText() {
      var list = document.getElementById('textList');
      try {
        var r = await fetch(base + '/text/list');
        var j = await r.json();
        var msgs = j.messages || [];
        if (!msgs.length) { list.innerHTML = '<p>暂无文本</p>'; return; }
        list.innerHTML = msgs.map(function(m, i) {
          var escaped = escapeHtml(m.text);
          return '<div class="text-item">' + escaped +
            '<button type="button" class="text-item-copy" data-index="' + i + '" aria-label="复制">复制</button></div>';
        }).join('');
        list.querySelectorAll('.text-item-copy').forEach(function(btn) {
          btn.onclick = async function() {
            var idx = parseInt(btn.getAttribute('data-index'), 10);
            var text = msgs[idx] && msgs[idx].text;
            if (text == null) return;
            try {
              if (navigator.clipboard && navigator.clipboard.writeText) {
                await navigator.clipboard.writeText(text);
              } else {
                var ta = document.createElement('textarea');
                ta.value = text;
                ta.style.position = 'fixed';
                ta.style.left = '-9999px';
                document.body.appendChild(ta);
                ta.select();
                document.execCommand('copy');
                document.body.removeChild(ta);
              }
              var oldText = btn.textContent;
              btn.textContent = '已复制';
              btn.classList.add('copied');
              setTimeout(function() { btn.textContent = oldText; btn.classList.remove('copied'); }, 1500);
            } catch (_) {
              btn.textContent = '复制失败';
              setTimeout(function() { btn.textContent = '复制'; }, 1500);
            }
          };
        });
      } catch (e) { list.innerHTML = '<p>加载失败</p>'; }
    }

    document.getElementById('refreshFiles').onclick = loadFiles;
    document.getElementById('refreshText').onclick = loadText;
    loadFiles();
    loadText();
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', run);
  } else {
    run();
  }
})();
