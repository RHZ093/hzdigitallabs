# hzdigitallabs.com

Web universal de todas las apps de HZ Digital Labs. Es independiente del
código de las apps: cada app vive en su propia carpeta y solo se enlaza con la
web por su URL de política de privacidad
(`https://hzdigitallabs.com/apps/<slug>/privacy/<idioma>`) y por compartir el
mismo `app-ads.txt`.

```
apps playstore/
├── hzdigitallabs-web/   esta web (un repositorio)
├── 1/                   Sopa de Letras (su propio repositorio)
├── sudoku/              Sudoku (su propio repositorio)
├── crucigrama/          Crucigrama (su propio repositorio)
├── Recovery/            Recupera Mensajes (su propio repositorio)
└── <siguiente-app>/     cada app nueva, su propio repositorio
```

Web de HZ Digital Labs: inicio, una página por app, soporte, políticas de
privacidad, `app-ads.txt` (AdMob) y `ads.txt` (AdSense). Es una web estática:
`build.py` la genera en `docs/` y GitHub Pages la sirve.

## Cambiar algo

1. Edita `site.json` (textos, apps, correo, AdSense) o las políticas
   (`content/<app>/privacy-policy-<idioma>.md`).
2. `python build.py`
3. Haz commit y push: GitHub Pages publica `docs/` en un minuto.

## Archivos en la raíz

Lo que pongas en `static/` se publica tal cual en la raíz del dominio (por
ejemplo, el archivo de verificación de Google Search Console).

## Añadir una app

1. Copia su ícono de 256 px a `assets/apps/<slug>.png` y sus políticas a
   `content/<slug>/privacy-policy-<idioma>.md`.
2. Añade una entrada en `apps` de `site.json` (slug, paquete, textos en `en`
   y `es`, carpeta con sus políticas).
3. En la app, usa como URL de la política
   `https://hzdigitallabs.com/apps/<slug>/privacy/<código>`.
4. Cuando esté publicada en Google Play, cambia su `status` a `published`: el
   botón pasa a enlazar a su ficha.

Todas las apps comparten el mismo `app-ads.txt`; no hay que tocarlo.

## AdSense

`adsense.enabled` en `site.json` activa los anuncios automáticos en todas las
páginas salvo las políticas de privacidad y la 404, y genera `ads.txt`. En
AdSense hay que crear el mensaje de consentimiento (Privacidad y mensajes →
Europa) para poder mostrar anuncios en el EEE, Reino Unido y Suiza.

## Dominio (DNS)

En el panel del dominio, zona DNS:

| Tipo | Nombre | Valor |
|---|---|---|
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | rhz093.github.io |

Borra antes cualquier otro registro A o CNAME de `@` y `www` (los de
"parking"). Los registros MX del correo no se tocan.
