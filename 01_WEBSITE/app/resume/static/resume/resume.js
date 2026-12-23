// Upload page: drag & drop, selected file name/size, Remove File, client-side checks, loading state.
// The server repeats every check; this script only gives earlier feedback.
(function () {
  const form = document.getElementById("rs-upload-form");
  if (!form) return;
  const input = document.getElementById("rs-file");
  const zone = document.getElementById("rs-dropzone");
  const box = document.getElementById("rs-selected");
  const nameEl = document.getElementById("rs-file-name");
  const sizeEl = document.getElementById("rs-file-size");
  const removeBtn = document.getElementById("rs-remove");
  const analyze = document.getElementById("rs-analyze");
  const err = document.getElementById("rs-client-error");
  const loading = document.getElementById("rs-loading");
  const maxBytes = parseInt(input.dataset.maxBytes, 10);

  const fmt = (b) => (b >= 1048576 ? (b / 1048576).toFixed(1) + " MB" : Math.max(1, Math.round(b / 1024)) + " KB");
  const showError = (msg) => { err.textContent = msg; err.hidden = !msg; };

  function refresh() {
    const f = input.files && input.files[0];
    showError("");
    if (!f) { box.hidden = true; analyze.disabled = true; return; }
    nameEl.textContent = f.name;
    sizeEl.textContent = " · " + fmt(f.size);
    box.hidden = false;
    if (!/\.pdf$/i.test(f.name)) { showError("Only PDF files are supported. Please upload your resume as a PDF."); analyze.disabled = true; return; }
    if (f.size === 0) { showError("The file is empty. Please choose another PDF."); analyze.disabled = true; return; }
    if (f.size > maxBytes) { showError("The file is larger than 10 MB. Please upload a smaller PDF."); analyze.disabled = true; return; }
    analyze.disabled = false;
  }

  input.addEventListener("change", refresh);
  removeBtn.addEventListener("click", () => { input.value = ""; refresh(); });
  ["dragenter", "dragover"].forEach((ev) => zone.addEventListener(ev, (e) => { e.preventDefault(); zone.classList.add("rs-drag"); }));
  ["dragleave", "drop"].forEach((ev) => zone.addEventListener(ev, (e) => { e.preventDefault(); zone.classList.remove("rs-drag"); }));
  zone.addEventListener("drop", (e) => {
    if (e.dataTransfer && e.dataTransfer.files.length) { input.files = e.dataTransfer.files; refresh(); }
  });
  form.addEventListener("submit", (e) => {
    if (analyze.disabled) { e.preventDefault(); if (!input.files.length) showError("Please choose a PDF file first."); return; }
    analyze.disabled = true;
    analyze.querySelector(".rs-btn-label").textContent = "Analyzing…";
    analyze.querySelector(".rs-spinner").hidden = false;
    loading.hidden = false;
  });
})();
