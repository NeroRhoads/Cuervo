#!/usr/bin/env python3
"""Convierte el codigo de Fossify Contacts (FossifyOrg/Contacts) en Cuervo.

Uso: python3 preparar.py <carpeta del codigo>
Si el codigo original cambio y algo no se encuentra, falla diciendo que.
"""
import pathlib
import re
import sys

# Empieza con org.fossify.contacts a proposito: Fossify Commons revisa
# "org.fossify." (aviso de version falsa) y "org.fossify.contacts" (bloqueo de numeros).
APP_ID = "org.fossify.contacts.cuervo"
NOMBRE = "Cuervo"

raiz = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")


def falla(msg):
    print(f"::error::preparar.py: {msg}")
    sys.exit(1)


def leer(rel):
    ruta = raiz / rel
    if not ruta.exists():
        falla(f"no existe {rel}")
    return ruta, ruta.read_text(encoding="utf-8")


def cambiar(rel, viejo_regex, nuevo, minimo=1, desc=""):
    ruta, t = leer(rel)
    t2, n = re.subn(viejo_regex, nuevo, t)
    if n < minimo:
        falla(f"no encontre {desc or viejo_regex} en {rel} ({n} de {minimo})")
    ruta.write_text(t2, encoding="utf-8")
    return n


# 1. ID de la app
cambiar("gradle.properties", r"(?m)^APP_ID=.*$", f"APP_ID={APP_ID}", desc="APP_ID")
# El namespace salia del APP_ID; se deja fijo para que Kotlin encuentre R y BuildConfig
cambiar("app/build.gradle.kts", r'namespace = project\.property\("APP_ID"\)\.toString\(\)',
        'namespace = "org.fossify.contacts"', desc="namespace")
print(f"[1] ID = {APP_ID}")

# 2. Alias de color del icono: Commons arma el nombre con el ID de la app
n = cambiar("app/src/main/AndroidManifest.xml",
            r'android:name="\.activities\.SplashActivity\.',
            'android:name="${applicationId}.activities.SplashActivity.',
            minimo=19, desc="los 19 alias de color del icono")
print(f"[2] {n} alias de color ajustados")

# 3. Nombre visible
res = raiz / "app/src/main/res"
n = 0
for f in res.glob("values*/strings.xml"):
    t = f.read_text(encoding="utf-8")
    t2 = re.sub(r'(<string name="app_launcher_name"[^>]*>)[^<]*(</string>)',
                lambda m: m.group(1) + NOMBRE + m.group(2), t)
    if t2 != t:
        f.write_text(t2, encoding="utf-8")
        n += 1
if n < 2:
    falla("no encontre app_launcher_name en los textos")
cambiar("app/src/main/res/values/donottranslate.xml",
        r'(<string name="app_name"[^>]*>)Fossify Contacts(</string>)',
        lambda m: m.group(1) + NOMBRE + m.group(2), desc="app_name")
print(f"[3] nombre cambiado en {n} idiomas")

# 4. Icono: cuervo posado en una rama sobre fondo dorado
CUERPO = """\
        <path android:fillColor="#15171F" android:pathData="M300 320L398 386L380 404L286 352Z"/>
        <path android:fillColor="#15171F" android:pathData="M190 232C216 196 300 192 342 234C374 266 364 330 318 354C272 376 214 360 194 318C182 292 182 256 190 232Z"/>
"""
FRENTE = f"""<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="512" android:viewportHeight="512">
    <group android:pivotX="256" android:pivotY="256" android:scaleX="0.82" android:scaleY="0.82">
        <path android:fillColor="#6B4423" android:pathData="M110 388h300a8 8 0 0 1 0 16H110a8 8 0 0 1 0-16z"/>
        <path android:fillColor="#2B2D33" android:pathData="M244 350h10v42h-10zM276 348h10v44h-10z"/>
{CUERPO}        <path android:fillColor="#15171F" android:pathData="M142 196A54 54 0 1 0 250 196A54 54 0 1 0 142 196Z"/>
        <path android:fillColor="#2B2D33" android:pathData="M150 176C124 180 102 190 82 206C106 210 130 214 156 218Z"/>
        <path android:fillColor="#3E4F93" android:pathData="M222 252C272 236 332 250 356 292C332 304 290 314 250 306C232 294 222 274 222 252Z"/>
        <path android:fillColor="#5C6FB8" android:pathData="M236 262C270 254 310 262 332 284C306 290 278 292 256 288C246 282 238 272 236 262Z"/>
        <path android:fillColor="#FFFFFF" android:pathData="M175 186A10 10 0 1 0 195 186A10 10 0 1 0 175 186Z"/>
        <path android:fillColor="#15171F" android:pathData="M180 186A5 5 0 1 0 190 186A5 5 0 1 0 180 186Z"/>
    </group>
</vector>
"""
MONO = """<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="512" android:viewportHeight="512">
    <group android:pivotX="256" android:pivotY="256" android:scaleX="0.82" android:scaleY="0.82">
        <path android:fillColor="#FFFFFF" android:pathData="M110 388h300a8 8 0 0 1 0 16H110a8 8 0 0 1 0-16z"/>
        <path android:fillColor="#FFFFFF" android:pathData="M244 350h10v42h-10zM276 348h10v44h-10z"/>
        <path android:fillColor="#FFFFFF" android:pathData="M300 320L398 386L380 404L286 352Z"/>
        <path android:fillColor="#FFFFFF" android:pathData="M190 232C216 196 300 192 342 234C374 266 364 330 318 354C272 376 214 360 194 318C182 292 182 256 190 232Z"/>
        <path android:fillColor="#FFFFFF" android:pathData="M150 176C124 180 102 190 82 206C106 210 130 214 156 218Z"/>
        <path android:fillColor="#FFFFFF" android:fillType="evenOdd" android:pathData="M142 196A54 54 0 1 0 250 196A54 54 0 1 0 142 196Z M175 186A10 10 0 1 0 195 186A10 10 0 1 0 175 186Z"/>
    </group>
</vector>
"""
FONDO = """<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="512" android:viewportHeight="512">
    <path android:fillColor="#F0B84B" android:pathData="M0 0h512v512H0z"/>
</vector>
"""
dr = res / "drawable"
leer("app/src/main/res/drawable/ic_launcher_foreground.xml")
leer("app/src/main/res/drawable/ic_launcher_monochrome.xml")
(dr / "ic_launcher_foreground.xml").write_text(FRENTE, encoding="utf-8")
(dr / "ic_launcher_monochrome.xml").write_text(MONO, encoding="utf-8")
(dr / "cuervo_fondo.xml").write_text(FONDO, encoding="utf-8")
# Solo el icono principal lleva el fondo dorado; los de colores conservan su color
cambiar("app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml",
        r'<background android:drawable="@color/color_primary"\s*/>',
        '<background android:drawable="@drawable/cuervo_fondo" />', desc="fondo del icono")
print("[4] icono de cuervo listo")

# 5. Tema Cuervo de fabrica (una sola vez): negro azulado con azul y violeta
#    de las plumas. Despues se puede cambiar en Ajustes -> Personalizar colores.
TEMA = '''
    private fun cuervoTemaInicial() {
        val prefs = getSharedPreferences("cuervo", MODE_PRIVATE)
        if (prefs.getBoolean("tema_listo", false)) return
        baseConfig.isSystemThemeEnabled = false
        baseConfig.backgroundColor = 0xFF14161C.toInt()
        baseConfig.textColor = 0xFFE4E7EF.toInt()
        baseConfig.primaryColor = 0xFF4A5FA8.toInt()
        baseConfig.accentColor = 0xFF8A6FD1.toInt()
        prefs.edit().putBoolean("tema_listo", true).apply()
    }
'''
rel = "app/src/main/kotlin/org/fossify/contacts/activities/MainActivity.kt"
cambiar(rel, r"(override fun onCreate\(savedInstanceState: Bundle\?\) \{\n)(\s*)(super\.onCreate\(savedInstanceState\))",
        lambda m: m.group(1) + m.group(2) + "cuervoTemaInicial()\n" + m.group(2) + m.group(3),
        desc="onCreate de MainActivity")
cambiar(rel, r"(\n    private fun checkContactPermissions\(\))",
        lambda m: "\n" + TEMA.rstrip("\n") + "\n" + m.group(1), desc="checkContactPermissions")
print("[5] tema Cuervo de fabrica")
print("Listo: codigo preparado para Cuervo")
