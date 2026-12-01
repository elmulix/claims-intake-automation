# Guía práctica: pipeline de CI/CD con GitHub Actions

Material de apoyo para la asignatura de DevOps. El pipeline vive en [`.github/workflows/ci-cd.yml`](../.github/workflows/ci-cd.yml) y se ejecuta sobre el código de este repositorio.

## Objetivos de aprendizaje

Al terminar la práctica podrás:

1. Explicar la diferencia entre integración continua (CI) y entrega continua (CD).
2. Leer y modificar un workflow de GitHub Actions: eventos, jobs, steps, dependencias y matrices.
3. Usar *quality gates* (lint, pruebas, cobertura) para impedir que un cambio defectuoso llegue a `main`.
4. Construir una imagen de contenedor y publicarla en un registro a partir de una etiqueta de versión.

## El flujo completo

```mermaid
flowchart LR
    A[push o pull request] --> B[Lint<br/>ruff]
    B --> C[Test<br/>pytest + cobertura<br/>Python 3.11 / 3.12 / 3.13]
    C --> D[Build<br/>imagen Docker]
    D --> E{¿Es una etiqueta v*?}
    E -- no --> F[Fin: cambio validado]
    E -- sí --> G[Publicar imagen<br/>en GHCR]
    G --> H[Crear GitHub Release]
```

| Etapa | Job | Qué valida o produce | Si falla… |
|---|---|---|---|
| CI | `lint` | Estilo y errores comunes con **ruff** | No se ejecutan las pruebas |
| CI | `test` | Pruebas unitarias en 3 versiones de Python y cobertura mínima de 70 % | No se construye la imagen |
| CI | `build` | La imagen Docker se construye y arranca | El cambio no es entregable |
| CD | `release` | Imagen publicada en GitHub Container Registry y *release* con notas automáticas | Solo corre con etiquetas `v*` |

## Conceptos clave en el archivo

- **`on:`** define los eventos: `push` y `pull_request` a `main`, etiquetas `v*` y ejecución manual (`workflow_dispatch`).
- **`needs:`** encadena jobs; un job solo corre si el anterior terminó bien.
- **`strategy.matrix`** ejecuta el mismo job en varias versiones de Python en paralelo.
- **`cache: pip`** y `cache-from: type=gha` reutilizan dependencias y capas de Docker para acelerar el pipeline.
- **`permissions:`** sigue el principio de mínimo privilegio: lectura por defecto y escritura solo en el job de *release*.
- **`concurrency:`** cancela ejecuciones viejas de la misma rama cuando llega un cambio nuevo.
- **`secrets.GITHUB_TOKEN`** es un token temporal que GitHub crea en cada ejecución; no hay que guardar contraseñas.

## Caso real: la primera ejecución falló

La primera vez que corrió este pipeline, `lint` y `test` pasaron, pero `build` falló al ejecutar la imagen:

```
PermissionError: [Errno 13] Permission denied: '/app/output'
```

El contenedor corre con un usuario sin privilegios (`appuser`), una buena práctica de seguridad, pero la carpeta `/app` pertenecía a `root`. La corrección fue una línea en el `Dockerfile` (`chown appuser:appuser /app`). Es justo el tipo de error que las pruebas unitarias no detectan y que el pipeline atrapa antes de llegar a producción. Revisa el historial de commits y la pestaña **Actions** para ver la ejecución fallida y la corrección.

## Práctica guiada

### 1. Prepara tu copia
1. Haz *fork* de este repositorio en tu cuenta de GitHub.
2. En tu fork, entra a **Actions** y habilita los workflows.

### 2. Ejecuta el pipeline localmente antes de subir
```bash
pip install -r requirements-dev.txt
ruff check .
pytest -q --cov=src --cov-fail-under=70
docker build -t claims-intake . && docker run --rm claims-intake
```

### 3. Rompe el pipeline a propósito
Crea una rama, cambia el texto esperado en `tests/test_intake.py` (por ejemplo `"Hello Jane"` por `"Hola Jane"`) y abre un *pull request*. Observa en **Actions** qué job falla y por qué el *build* ya no se ejecuta.

### 4. Agrega una protección de rama
En **Settings → Branches**, crea una regla para `main` que exija que los checks `Lint` y `Test` pasen antes de hacer *merge*. Repite el paso 3 y comprueba que GitHub bloquea el *merge*.

### 5. Haz una entrega
```bash
git tag v1.0.0
git push origin v1.0.0
```
Revisa que se cree la *release* y que la imagen aparezca en **Packages** de tu perfil.

## Ejercicios para entregar

1. **Seguridad:** agrega un job que ejecute `pip-audit` sobre las dependencias y que falle si encuentra vulnerabilidades.
2. **Calidad:** sube el umbral de cobertura a 90 % y escribe las pruebas que falten para cumplirlo.
3. **Entornos:** agrega un job `deploy-staging` que dependa de `build`, use un *environment* llamado `staging` con aprobación manual y solo imprima la etiqueta de la imagen que desplegaría.
4. **Reflexión (media cuartilla):** ¿qué riesgos de negocio reduce cada etapa del pipeline y cuál eliminarías si tuvieras que entregar en la mitad del tiempo?

## Criterios de evaluación sugeridos

| Criterio | Peso |
|---|---|
| El pipeline corre en verde en el fork del alumno | 25 % |
| Ejercicios 1 a 3 funcionando | 45 % |
| Protección de rama configurada (evidencia con captura) | 10 % |
| Reflexión con argumentos de negocio y técnicos | 20 % |

---
Autor: Alberto López Cardoza · Material de libre uso con fines educativos (licencia MIT del repositorio).
