# Mate con el tema propio ya aplicado.
# Construir y publicar: ver README.md, «Imagen propia».
FROM ghcr.io/protossblaster/leapmotor-mate:5.16.2@sha256:bef27c1ff89ab4c2d30cf68cf95ca68cabbbc17f4ea195889d6aaaff37a8042e
COPY . /theme
# Un fallo aquí para la construcción, en vez de arrancar con el aspecto original.
RUN python3 -c "import runpy; runpy.run_path('/theme/patch.py', run_name='theme')['apply']()"
