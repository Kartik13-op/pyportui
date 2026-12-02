"use strict";

// pywebview initializes window.pywebview.api after the native bridge is ready.
window.pyport = Object.freeze({
  async call(name, ...args) {
    if (!window.pywebview || !window.pywebview.api) {
      throw new Error("pyportui bridge is not ready yet.");
    }
    const response = await window.pywebview.api.invoke(name, args);
    if (!response || response.ok !== true) {
      throw new Error(response && response.error ? response.error : "Python call failed.");
    }
    return response.result;
  }
});

function pyportShowError(element, message) {
  let target = element.closest("form")?.querySelector("[py-error]") || document.querySelector("[py-error]");
  if (!target) {
    target = document.createElement("div");
    target.setAttribute("py-error", "");
    target.setAttribute("role", "alert");
    element.insertAdjacentElement("afterend", target);
  }
  target.textContent = message;
}

async function pyportBind(element, event) {
  const name = element.getAttribute(`py-${event.type}`);
  let args = [];
  const data = element.getAttribute("py-data");
  if (data) {
    try {
      args = data === "$value" ? [element.value] : JSON.parse(data);
      if (!Array.isArray(args)) args = [args];
    } catch (error) {
      pyportShowError(element, `Invalid py-data: ${error.message}`);
      return;
    }
  } else if (event.type === "submit" && element instanceof HTMLFormElement) {
    args = [Object.fromEntries(new FormData(element).entries())];
  } else if (element.matches("input, textarea, select")) {
    args = [element.value];
  } else if (element.hasAttribute("py-data")) {
    args = [element.getAttribute("py-data")];
  }
  try {
    const result = await window.pyport.call(name, ...args);
    const selector = element.getAttribute("py-output");
    if (selector) {
      const output = document.querySelector(selector);
      if (output) output.innerHTML = result == null ? "" : String(result);
    }
    const errorTarget = element.closest("form")?.querySelector("[py-error]") || document.querySelector("[py-error]");
    if (errorTarget) errorTarget.textContent = "";
  } catch (error) {
    pyportShowError(element, error.message);
  }
}

for (const type of ["click", "change", "input", "submit"]) {
  document.addEventListener(type, (event) => {
    const element = type === "submit" ? event.target.closest("form[py-submit]") : event.target.closest(`[py-${type}]`);
    if (!element) return;
    if (type === "submit") event.preventDefault();
    pyportBind(element, event);
  });
}
