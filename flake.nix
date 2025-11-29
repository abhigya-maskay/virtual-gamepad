{
  description = "Virtual Gamepad - Emulate a gamepad using keyboard input on Linux";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = nixpkgs.legacyPackages.${system};

        pythonEnv = pkgs.python311.withPackages (ps: with ps; [
          evdev
          pyyaml
          xlib
        ]);

        virtualGamepad = pkgs.python311Packages.buildPythonApplication rec {
          pname = "virtual-gamepad";
          version = "1.0.0";

          src = ./.;

          propagatedBuildInputs = with pkgs.python311Packages; [
            evdev
            pyyaml
            xlib
          ];

          format = "pyproject";

          nativeBuildInputs = with pkgs.python311Packages; [
            poetry-core
          ];

          meta = with pkgs.lib; {
            description = "Virtual gamepad emulator using keyboard input";
            license = licenses.mit;
            maintainers = [];
          };
        };
      in
      {
        # Development shell
        devShells.default = pkgs.mkShell {
          buildInputs = with pkgs; [
            pythonEnv
            linuxHeaders

            # Development tools
            python311Packages.pytest
          ];

          shellHook = ''
            echo "Virtual Gamepad Development Environment"
            echo "========================================"
            echo "Python: ${pythonEnv}/bin/python"
            echo "Available commands:"
            echo "  python -m virtual_gamepad.main    # Run the virtual gamepad"
            echo "  python test_setup.py               # Test setup"
            echo "  nix run                            # Run as flake app"
            echo ""
            echo "Your custom configuration is in: config.yaml"
            export PYTHONPATH="$PWD/src:$PYTHONPATH"
          '';
        };

        # Package the application
        packages = {
          default = virtualGamepad;
          virtual-gamepad = virtualGamepad;
        };

        # Make it runnable with `nix run`
        apps.default = flake-utils.lib.mkApp {
          drv = pkgs.writeShellScriptBin "virtual-gamepad" ''
            export PYTHONPATH="${./.}/src:${pythonEnv}/${pkgs.python311.sitePackages}:$PYTHONPATH"
            # Use current directory instead of nix store copy
            exec ${pythonEnv}/bin/python -m virtual_gamepad.main "$@"
          '';
        };

        # Alternative app that includes the source directory
        apps.virtual-gamepad-dev = flake-utils.lib.mkApp {
          drv = pkgs.writeShellScriptBin "virtual-gamepad-dev" ''
            export PYTHONPATH="${./.}/src:${pythonEnv}/${pkgs.python311.sitePackages}:$PYTHONPATH"
            cd ${./.}
            exec ${pythonEnv}/bin/python -m virtual_gamepad.main "$@"
          '';
        };
      });
}