// Archivo: static/js/register_paquete.js

document.addEventListener("DOMContentLoaded", () => {
    const API_URL = "http://127.0.0.1:5000";

    /* ==================== REGISTRAR PAQUETE ==================== */
    const formRegister = document.getElementById("formPaqueteRegister");
    const mensaje = document.getElementById("registrar");

    if (formRegister) {
        formRegister.addEventListener("submit", async (e) => {
            e.preventDefault();

            const datos = {
                altura: document.querySelector("[name='altura']").value,
                ancho: document.querySelector("[name='ancho']").value,
                largo: document.querySelector("[name='largo']").value,
                tipo: document.querySelector("[name='tipo']").value,
                peso: document.querySelector("[name='peso']").value,
                contenido: document.querySelector("[name='contenido']").value,
                nombre_emisor: document.querySelector("[name='nombre_emisor']").value,
                telefono_emisor: document.querySelector("[name='telefono_emisor']").value,
                nombre_receptor: document.querySelector("[name='nombre_receptor']").value,
                telefono_receptor: document.querySelector("[name='telefono_receptor']").value,
                palabra_paquete: document.querySelector("[name='palabra_paquete']").value,
                numero: document.querySelector("[name='numero']").value,
                calle: document.querySelector("[name='calle']").value,
                colonia: document.querySelector("[name='colonia']").value,
                municipio: document.querySelector("[name='municipio']").value,
                estado: document.querySelector("[name='estado']").value
            };

            mensaje.textContent = "Registrando paquete...";
            mensaje.style.color = "gray";

            try {
                const respuesta = await fetch(`${API_URL}/registrar_paquete`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(datos)
                });

                const resultado = await respuesta.json();

                if (respuesta.ok && resultado.exito) {
                    mensaje.textContent = `✅ Paquete registrado con éxito. ID: ${resultado.id_paquete}`;
                    mensaje.style.color = "green";
                    formRegister.reset();
                } else {
                    mensaje.textContent = resultado.mensaje || "Error al registrar el paquete.";
                    mensaje.style.color = "red";
                }
            } catch (error) {
                console.error("Error al registrar paquete:", error);
                mensaje.textContent = "❌ Error al conectar o procesar la solicitud.";
                mensaje.style.color = "red";
            }
        });
    }

    /* ==================== EDITAR PAQUETE ==================== */
    const formEditar = document.getElementById("formPaqueteEditar");
    if (formEditar) {
        formEditar.addEventListener("submit", async (e) => {
            e.preventDefault();

            const datosEditar = {
                id_paquete: document.querySelector("#formPaqueteEditar [name='id_paquete']").value,
                peso: document.querySelector("#formPaqueteEditar [name='peso']").value,
                tipo: document.querySelector("#formPaqueteEditar [name='tipo']").value,
                contenido: document.querySelector("#formPaqueteEditar [name='contenido']").value,
                palabra_paquete: document.querySelector("#formPaqueteEditar [name='palabra_paquete']").value
            };

            try {
                const respuesta = await fetch(`${API_URL}/editar_paquete`, {
                    method: "PUT",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(datosEditar)
                });

                const resultado = await respuesta.json();

                if (respuesta.ok && resultado.exito) {
                    alert("✅ Paquete actualizado correctamente.");
                    formEditar.reset();
                } else {
                    alert(resultado.mensaje || "Error al actualizar el paquete.");
                }
            } catch (error) {
                console.error("Error al editar paquete:", error);
                alert("❌ Error al conectar o procesar la solicitud.");
            }
        });
    }

    /* ==================== ELIMINAR PAQUETE ==================== */
    const formEliminar = document.getElementById("formPaqueteEliminar");
    if (formEliminar) {
        formEliminar.addEventListener("submit", async (e) => {
            e.preventDefault();

            const idPaquete = document.querySelector("#formPaqueteEliminar [name='id_paquete']").value;

            if (!confirm(`¿Seguro que deseas eliminar el paquete con ID ${idPaquete}?`)) return;

            try {
                const respuesta = await fetch(`${API_URL}/eliminar_paquete/${idPaquete}`, {
                    method: "DELETE"
                });

                const resultado = await respuesta.json();

                if (respuesta.ok && resultado.exito) {
                    alert("🗑️ Paquete eliminado correctamente.");
                    formEliminar.reset();
                } else {
                    alert(resultado.mensaje || "Error al eliminar el paquete.");
                }
            } catch (error) {
                console.error("Error al eliminar paquete:", error);
                alert("❌ Error al conectar o procesar la solicitud.");
            }
        });
    }
});
