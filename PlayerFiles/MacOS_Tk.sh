TCLTK="$(brew --prefix tcl-tk@8)"

env \
  PATH="$TCLTK/bin:$PATH" \
  LDFLAGS="-L$TCLTK/lib" \
  CPPFLAGS="-I$TCLTK/include" \
  PKG_CONFIG_PATH="$TCLTK/lib/pkgconfig" \
  PYTHON_CONFIGURE_OPTS="--with-tcltk-includes='-I$TCLTK/include' --with-tcltk-libs='-L$TCLTK/lib -ltcl8.6 -ltk8.6'" \
  pyenv install 3.11.8