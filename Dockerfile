# Mate con el tema propio ya aplicado.
# Construir y publicar: ver README.md, «Imagen propia».
FROM ghcr.io/protossblaster/leapmotor-mate:5.15.3@sha256:06d2c883c2dd6e7fbd61315e5657cdeb66d960d251eb0f3494a490563ac84a87
COPY . /theme
# Un fallo aquí para la construcción, en vez de arrancar con el aspecto original.
RUN python3 -c "import runpy; runpy.run_path('/theme/patch.py', run_name='theme')['apply']()"
