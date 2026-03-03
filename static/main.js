    const dropzone = document.getElementById("dropzone");
    const convertForm = document.getElementById("convertForm");
    const fileInput = document.getElementById("fileInput");
    const convertBtn = document.getElementById("convertBtn");
    const downloadBtn = document.getElementById("downloadBtn");
    const statusText = document.getElementById("status");
    const spinner = document.getElementById("spinner");
    const statsText = document.getElementById("stats");
    const result = document.getElementById("result");
    const preview = document.getElementById("preview");
    
    const qualitySlider = document.getElementById("qualitySlider");
    const qualityValue = document.getElementById("qualityValue");

    const allowedExt = [".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".gif", ".webp"];

    let previewObjectUrl = null;
    let convertedBlob = null;
    let convertedFilename = "resultado.webp";

    // Actualizar UI del Slider
    qualitySlider.addEventListener("input", (e) => {
      qualityValue.textContent = `${e.target.value}%`;
    });

    function setStatus(message, isError = false, showSpinner = false) {
      statusText.textContent = message;
      statusText.className = isError ? "status error" : "status";
      showSpinner ? spinner.classList.add("active") : spinner.classList.remove("active");
    }

    function formatBytes(bytes, decimals = 2) {
      if (bytes === 0) return '0 Bytes';
      const k = 1024;
      const dm = decimals < 0 ? 0 : decimals;
      const sizes = ['Bytes', 'KB', 'MB', 'GB'];
      const i = Math.floor(Math.log(bytes) / Math.log(k));
      return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
    }

    function clearUI() {
      if (previewObjectUrl) { URL.revokeObjectURL(previewObjectUrl); previewObjectUrl = null; }
      convertedBlob = null;
      convertedFilename = "resultado.webp";
      preview.removeAttribute("src");
      result.classList.add("hidden");
      statsText.classList.add("hidden");
      downloadBtn.classList.add("disabled");
      downloadBtn.setAttribute("aria-disabled", "true");
    }

    function parseFilename(headers) {
      const disposition = headers.get("Content-Disposition");
      if (!disposition) return "resultado.webp";
      const match = disposition.match(/filename="?([^"]+)"?/i);
      return match ? match[1] : "resultado.webp";
    }

    async function processConversion(files) {
      clearUI();

      if (!files || files.length === 0) {
        setStatus("Selecciona al menos una imagen.", true);
        return;
      }

      let totalOriginalSize = 0;
      const formData = new FormData();
      formData.append("quality", qualitySlider.value);
      
      for (let file of files) {
        const ext = file.name.substring(file.name.lastIndexOf('.')).toLowerCase();
        if (!allowedExt.includes(ext)) {
          setStatus(`Formato no soportado: ${file.name}`, true);
          return;
        }
        formData.append("images", file);
        totalOriginalSize += file.size;
      }

      convertBtn.disabled = true;
      setStatus(`Procesando ${files.length} archivo(s)...`, false, true);

      try {
        const response = await fetch("/convert", { method: "POST", body: formData });

        if (!response.ok) {
          let errorMsg = "Error del servidor.";
          try { const data = await response.json(); if (data.error) errorMsg = data.error; } catch(e){}
          setStatus(errorMsg, true);
          return;
        }

        convertedBlob = await response.blob();
        convertedFilename = parseFilename(response.headers);
        
        // Estadísticas de ahorro
        const savedBytes = totalOriginalSize - convertedBlob.size;
        const savedPercent = ((savedBytes / totalOriginalSize) * 100).toFixed(1);
        
        statsText.classList.remove("hidden");
        if (savedBytes > 0) {
            statsText.textContent = `Ahorro total: ${formatBytes(savedBytes)} (${savedPercent}%) | Original: ${formatBytes(totalOriginalSize)} → Nuevo: ${formatBytes(convertedBlob.size)}`;
        } else {
            statsText.textContent = `Tamaño optimizado: ${formatBytes(convertedBlob.size)} (La calidad seleccionada generó un archivo similar o mayor)`;
            statsText.style.color = "var(--muted)";
        }

        // Si es una sola imagen, mostrar vista previa
        if (files.length === 1 && convertedBlob.type.includes("image")) {
          previewObjectUrl = URL.createObjectURL(convertedBlob);
          preview.src = previewObjectUrl;
          result.classList.remove("hidden");
        }

        downloadBtn.classList.remove("disabled");
        downloadBtn.setAttribute("aria-disabled", "false");
        setStatus(files.length > 1 ? "¡Lote convertido exitosamente!" : "¡Conversión lista!", false, false);
        
      } catch (error) {
        setStatus("Error de red. Verifica que el servidor Flask esté activo.", true, false);
      } finally {
        convertBtn.disabled = false;
      }
    }

    // Eventos de Descarga
    downloadBtn.addEventListener("click", (e) => {
      e.preventDefault();
      if (!convertedBlob) return;
      const url = URL.createObjectURL(convertedBlob);
      const a = document.createElement("a");
      a.href = url;
      a.download = convertedFilename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    });

    // Eventos de Formulario y Archivos
    fileInput.addEventListener("change", () => {
      if (fileInput.files.length > 0) processConversion(fileInput.files);
    });

    convertForm.addEventListener("submit", (e) => {
      e.preventDefault();
      if (fileInput.files.length > 0) processConversion(fileInput.files);
      else setStatus("Selecciona una imagen primero.", true);
    });

    // Drag and Drop
    dropzone.addEventListener("click", () => fileInput.click());
    dropzone.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fileInput.click(); } });

    ["dragenter", "dragover", "dragleave", "drop"].forEach(name => {
      dropzone.addEventListener(name, (e) => e.preventDefault());
    });

    ["dragenter", "dragover"].forEach(name => {
      dropzone.addEventListener(name, () => dropzone.classList.add("is-dragging"));
    });

    ["dragleave", "drop"].forEach(name => {
      dropzone.addEventListener(name, () => dropzone.classList.remove("is-dragging"));
    });

    dropzone.addEventListener("drop", (e) => {
      const files = e.dataTransfer.files;
      if (files.length > 0) {
        fileInput.files = files; // Asignamos al input real
        processConversion(files);
      }
    });

    // Prevenir comportamientos por defecto fuera de la zona
    window.addEventListener("dragover", e => e.preventDefault());
    window.addEventListener("drop", e => e.preventDefault());
