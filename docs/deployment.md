# Despliegue del informe en Cloudflare Pages

Este documento describe cómo publicar el informe HTML en Cloudflare Pages **sin acceso ni contraseña**. Lea la advertencia antes de seguir los pasos.

## Advertencia: qué queda público

El informe HTML incrusta datos del libro `src/MTL New Hire Coding Exercise.xlsx`, incluidas las 72.151 filas de Bucket Data. Cualquiera que tenga la dirección puede leer esos datos, y los buscadores o cachés pueden conservar copias aunque después se borre el sitio. Antes de publicar, confirme que la empresa permite compartir esos datos.

El repositorio sigue privado. Lo que se publica es sólo el HTML generado, nunca el libro ni el código fuente.

## Antes de desplegar: revisiones

Ejecute estas revisiones en la máquina local. Todas deben dar el resultado indicado.

1. El repositorio es privado:

   ```powershell
   gh repo view gaaguile/msense01 --json visibility --jq .visibility
   ```

   Resultado esperado: `PRIVATE`.

2. El libro y el informe no están en git:

   ```powershell
   git check-ignore -v "src/MTL New Hire Coding Exercise.xlsx" msense01_report.html
   ```

   Resultado esperado: ambas rutas aparecen con su regla en `.gitignore`.

3. No hay secretos en los archivos versionados:

   ```powershell
   git ls-files | Select-String -Pattern "(?i)(api[_-]?key|secret|token|password)"
   ```

   Resultado esperado: ninguna línea, salvo que sea texto de documentación.

4. No hay reglas de Cloudflare Access para el dominio del informe. Revise **Zero Trust** → **Access controls** → **Applications**. Si la aplicación existe y no tiene una regla Bypass para **Everyone**, el sitio pedirá inicio de sesión.

5. Las pruebas pasan:

   ```powershell
   & "C:\Users\Gabo\miniconda38\envs\msense01\python.exe" -m pytest -q
   ```

## Generar el informe

Desde la carpeta del proyecto:

```powershell
cd D:\Repo\Msense01
& "C:\Users\Gabo\miniconda38\envs\msense01\python.exe" -m msense01 "src\MTL New Hire Coding Exercise.xlsx" --out msense01_report.html
```

## Desplegar

Prepare una carpeta que contenga sólo `index.html`:

```powershell
New-Item -ItemType Directory -Force -Path "C:\msense01-pages" | Out-Null
Copy-Item "D:\Repo\Msense01\msense01_report.html" "C:\msense01-pages\index.html" -Force
```

Suba la carpeta. El nombre del proyecto debe ser el mismo en cada despliegue:

```powershell
$env:WRANGLER_HIDE_BANNER="true"; wrangler pages deploy "C:\msense01-pages" --project-name msense01-report --branch main --commit-dirty=true
```

La primera vez, cree antes el proyecto con `wrangler pages project create msense01-report --production-branch main --force`. Ese proyecto se crea en Pages; no pase `--force` en los comandos siguientes.

Wrangler debe tener sesión iniciada en su cuenta. Si pide volver a entrar, ejecute `wrangler login` usted mismo.

## Dominio propio

Un dominio se añade en el panel de Cloudflare: **Workers & Pages** → el proyecto → **Custom domains**. El dominio debe ser una zona de la misma cuenta.

## Retirar el sitio

Retire el dominio propio, elimine la aplicación de Access si la creó, y luego elimine el proyecto con `wrangler pages project delete msense01-report --yes`. Cloudflare no elimina un proyecto mientras tenga un dominio personalizado asociado.
