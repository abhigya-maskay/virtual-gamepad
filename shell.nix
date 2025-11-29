{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  buildInputs = with pkgs; [
    python311
    poetry
    linuxHeaders

    # Pre-built Python packages from nixpkgs
    python311Packages.evdev
    python311Packages.pyyaml

    # For X11 keyboard capture
    python311Packages.python-xlib
  ];

  shellHook = ''
    export LD_LIBRARY_PATH="${pkgs.stdenv.cc.cc.lib}/lib:$LD_LIBRARY_PATH"

    # Make evdev available to Poetry
    export PYTHONPATH="${pkgs.python311Packages.evdev}/lib/python3.11/site-packages:$PYTHONPATH"
    export PYTHONPATH="${pkgs.python311Packages.pyyaml}/lib/python3.11/site-packages:$PYTHONPATH"
    export PYTHONPATH="${pkgs.python311Packages.python-xlib}/lib/python3.11/site-packages:$PYTHONPATH"
  '';
}