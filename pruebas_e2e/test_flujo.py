"""Prueba de extremo a extremo: recorre la interfaz como un usuario (requiere la API y la interfaz en ejecución).

Uso:  pip install pytest playwright && playwright install chromium
      pytest pruebas_e2e            (opcional: CAPTURAS=carpeta para guardar las pantallas)
"""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

WEB = os.getenv("MMTD_WEB", "http://127.0.0.1:3000")
EJEMPLO = Path(__file__).resolve().parents[1] / "backend" / "ejemplos" / "evidencia_ejemplo.yaml"
CAPTURAS = os.getenv("CAPTURAS")


def captura(pagina, nombre, **kw):
    if CAPTURAS:
        pagina.screenshot(path=str(Path(CAPTURAS) / nombre), **kw)


def test_flujo_completo(tmp_path):
    with sync_playwright() as p:
        navegador = p.chromium.launch()
        pg = navegador.new_page(viewport={"width": 1240, "height": 760}, device_scale_factor=2)
        errores = []
        pg.on("console", lambda m: errores.append(m.text) if m.type == "error" else None)

        # 1. Inicio: perfil legal e importación de evidencia (Nivel B)
        pg.goto(WEB)
        pg.click("text=Ninguno")
        pg.set_input_files("input[type=file]", str(EJEMPLO))
        pg.wait_for_selector(".aviso.ok")
        assert "55 respuestas" in pg.inner_text(".aviso.ok")
        captura(pg, "Figura_10.1_Pantalla_inicio.png", full_page=True)

        # 2. Cuestionario prellenado
        pg.click("text=Continuar al cuestionario")
        # Versión 1.1 (A-01): botón para avanzar a la siguiente dimensión
        pg.click("text=Siguiente: D2 Clasificación")
        assert "D2" in pg.inner_text(".tab.activo")
        pg.click("text=D4 Control de Acceso basado en Linaje")
        assert pg.locator(".resp button.No").count() >= 1
        # Versión 1.1 (A-05): ayuda sobre el linaje de datos en D4
        assert pg.locator("details.glosario").count() == 1
        pg.set_viewport_size({"width": 1240, "height": 900})
        captura(pg, "Figura_10.2_Pantalla_cuestionario.png", clip={"x": 0, "y": 0, "width": 1240, "height": 900})

        # 3. Resultados: mismo diagnóstico que el ejemplo de la sección 9.8
        pg.click("text=Calcular diagnóstico")
        pg.wait_for_selector("text=Roadmap de brechas priorizadas")
        assert pg.inner_text(".kpi.global .v") == "Nivel 1 · Inicial"
        assert pg.locator(".ola").count() == 2
        assert pg.locator(".ola").first.locator(".tit").inner_text().startswith("D4-N2-b")
        # Versión 1.1 (A-02 y A-09): explicación de las olas y exportación a PDF
        assert pg.locator(".ola-ayuda").count() == 1
        assert pg.locator("text=Imprimir o guardar como PDF").count() == 1
        captura(pg, "Figura_10.3_Pantalla_resultados.png", full_page=True)

        # 4. Seguridad: un YAML con instrucciones de ejecución se rechaza con un mensaje
        pg.click("text=1 · Inicio")
        ataque = tmp_path / "ataque.yaml"
        ataque.write_text('version_esquema: "1.0"\nrespuestas: !!python/object/apply:os.system ["id"]\n')
        pg.set_input_files("input[type=file]", str(ataque))
        pg.wait_for_selector(".aviso.error")
        assert "rechazado" in pg.inner_text(".aviso.error")

        assert [e for e in errores if "status of 422" not in e] == []  # el 422 es el rechazo esperado
        navegador.close()
