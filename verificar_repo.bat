@echo off
echo ============================
echo 1️⃣ Verificando rama actual
git branch
echo.

echo ============================
echo 2️⃣ Verificando remote
git remote -v
echo.

echo ============================
echo 3️⃣ Verificando cambios locales
git status
echo.

echo ============================
echo 4️⃣ Verificando historial de commits
git log --oneline --graph --all -n 5
echo.

echo ============================
echo 5️⃣ Probando push (solo si quieres)
echo Si quieres hacer push, presiona Ctrl+C para cancelar
pause
git push -u origin main
echo.

echo ============================
echo 6️⃣ Probando ejecución local de la app
echo Verificando que Python y dependencias estén disponibles...
python --version
if exist "requirements.txt" (
    echo Instalando dependencias...
    pip install -r requirements.txt
)
echo Ejecutando la app...
python app.py
pause