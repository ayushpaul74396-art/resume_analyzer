document.addEventListener("DOMContentLoaded", () => {
  // Drag-and-drop file upload feedback
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("resume_file");
  const fileNameLabel = document.getElementById("file-name-label");
  const form = document.getElementById("analyze-form");
  const submitBtn = document.getElementById("submit-btn");

  if (dropzone && fileInput) {
    ["dragenter", "dragover"].forEach((evt) => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.add("dropzone-active");
      });
    });

    ["dragleave", "drop"].forEach((evt) => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.remove("dropzone-active");
      });
    });

    dropzone.addEventListener("drop", (e) => {
      if (e.dataTransfer && e.dataTransfer.files.length > 0) {
        fileInput.files = e.dataTransfer.files;
        updateFileLabel(e.dataTransfer.files[0]);
      }
    });

    fileInput.addEventListener("change", () => {
      if (fileInput.files && fileInput.files.length > 0) {
        updateFileLabel(fileInput.files[0]);
      }
    });
  }

  function updateFileLabel(file) {
    if (!fileNameLabel) return;
    const sizeKb = (file.size / 1024).toFixed(1);
    fileNameLabel.textContent = `Selected: ${file.name} (${sizeKb} KB)`;
    fileNameLabel.classList.remove("text-zinc-400");
    fileNameLabel.classList.add("text-emerald-400");
  }

  if (form && submitBtn) {
    form.addEventListener("submit", () => {
      submitBtn.disabled = true;
      submitBtn.textContent = "Analyzing resume...";
      submitBtn.classList.add("opacity-75");
    });
  }
});
