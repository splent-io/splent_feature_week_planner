// Agenda semanal: el texto de cada día se guarda solo al dejar de escribir un momento y al salir
// del cuadro o de la página. Sin JavaScript, cada día tiene su botón de guardar.
document.addEventListener("DOMContentLoaded", function () {
  var ESPERA = 700;
  var estado = document.querySelector(".estado-guardado");

  document.querySelectorAll(".semana-dia").forEach(function (form) {
    var cuadro = form.elements.texto;
    var guardado = cuadro.value, enviando = false, temporizador = null;

    function guardar() {
      clearTimeout(temporizador);
      if (enviando || cuadro.value === guardado) return;
      enviando = true;
      var valor = cuadro.value;
      estado.textContent = "Guardando…";
      // keepalive: para que termine aunque se esté cambiando de semana
      fetch(form.action, { method: "POST", body: new FormData(form), credentials: "same-origin", keepalive: true,
                           headers: { "X-Autoguardado": "1" } })
        .then(function (r) {
          if (!r.ok) throw r;
          guardado = valor;
          estado.textContent = "Guardado ✓";
        })
        .catch(function () { estado.textContent = "No se ha podido guardar"; })
        .then(function () {
          enviando = false;
          // lo que se haya escrito mientras se guardaba
          if (cuadro.value !== valor) guardar();
        });
    }

    function programar() {
      clearTimeout(temporizador);
      temporizador = setTimeout(guardar, ESPERA);
    }
    // Lo que hay en la línea del cursor, hasta el cursor
    function inicioDeLinea() {
      return cuadro.value.lastIndexOf("\n", cuadro.selectionStart - 1) + 1;
    }
    // Viñetas: «- » al empezar una línea se convierte en «• »
    cuadro.addEventListener("input", function (e) {
      if (!e.isComposing && (e.inputType || "").indexOf("insert") === 0 && cuadro.selectionStart === cuadro.selectionEnd) {
        var inicio = inicioDeLinea();
        if (/^\s*- $/.test(cuadro.value.slice(inicio, cuadro.selectionStart))) {
          cuadro.setRangeText("• ", cuadro.selectionStart - 2, cuadro.selectionStart, "end");
        }
      }
      programar();
    });
    // Enter en una línea con viñeta empieza otra; en una viñeta vacía, termina la lista
    cuadro.addEventListener("keydown", function (e) {
      if (e.key !== "Enter" || e.shiftKey || e.isComposing) return;
      var inicio = inicioDeLinea(), linea = cuadro.value.slice(inicio, cuadro.selectionStart);
      var vineta = linea.match(/^\s*• /);
      if (!vineta) return;
      e.preventDefault();
      if (linea === vineta[0] && cuadro.selectionStart === cuadro.selectionEnd) {
        cuadro.setRangeText("", inicio, cuadro.selectionStart, "end");
      } else {
        cuadro.setRangeText("\n" + vineta[0], cuadro.selectionStart, cuadro.selectionEnd, "end");
      }
      programar();
    });
    cuadro.addEventListener("blur", guardar);
    window.addEventListener("pagehide", guardar);
  });

  // --- Desplegable de la semana: se cierra al hacer clic fuera o con Escape, y sus flechas cambian
  //     de mes sin recargar la página
  var desplegable = document.querySelector(".desplegable");
  document.addEventListener("click", function (e) {
    if (!desplegable.contains(e.target)) desplegable.open = false;
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") desplegable.open = false;
  });
  var panel = desplegable.querySelector(".desplegable-panel");
  panel.addEventListener("click", function (e) {
    var flecha = e.target.closest(".panel-flecha");
    if (!flecha) return;
    e.preventDefault();
    fetch(flecha.href, { credentials: "same-origin" })
      .then(function (r) {
        if (!r.ok) throw r;
        return r.text();
      })
      .then(function (html) {
        var nuevo = new DOMParser().parseFromString(html, "text/html").querySelector(".desplegable-panel");
        if (!nuevo) throw new Error("sin panel");  // p. ej. la sesión ha caducado
        panel.innerHTML = nuevo.innerHTML;
      })
      .catch(function () { location.assign(flecha.href); });
  });
});
