document.addEventListener("DOMContentLoaded", function () {
    const resumeInput = document.getElementById("resume");
    const fileName = document.getElementById("fileName");

    if (resumeInput && fileName) {
        resumeInput.addEventListener("change", function () {
            fileName.textContent = resumeInput.files.length ? resumeInput.files[0].name : "PDF or DOCX, up to 8 MB";
        });
    }

    document.querySelectorAll(".progress span[data-score]").forEach(function (bar) {
        const score = bar.getAttribute("data-score");
        window.setTimeout(function () {
            bar.style.width = score + "%";
        }, 120);
    });
});
