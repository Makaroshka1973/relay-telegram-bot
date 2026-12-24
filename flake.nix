{
  description = "Mak's relay Telegram bot";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils }:
    (flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = nixpkgs.legacyPackages.${system};

        tgcrypto = pkgs.python3Packages.buildPythonPackage rec {
          pname = "tgcrypto_pyrofork";
          version = "1.2.8";
          format = "setuptools";

          src = pkgs.python3Packages.fetchPypi {
            inherit pname version;
            hash = "sha256-EGMXssQsxfzXR1pQZH/uLaMEB2zfzSRE9y1SVJJ7Kvo=";
          };

          doCheck = false;
        };

        pyrotgfork = pkgs.python3Packages.buildPythonPackage rec {
          pname = "pyrotgfork";
          version = "2.2.24";
          format = "pyproject";

          src = pkgs.python3Packages.fetchPypi {
            inherit pname version;
            hash = "sha256-iQUW7IoFWUyWysH9dNP4ylXE3Dg5N/nlUnloQS+Pb94=";
          };

          nativeBuildInputs = with pkgs.python3Packages; [
            hatchling
            setuptools-scm
          ];

          propagatedBuildInputs = with pkgs.python3Packages; [
            pyaes
            pysocks
            tgcrypto
          ];

          doCheck = false;
        };
        
        # Define python and required libraries
        pythonEnv = pkgs.python3.withPackages (ps: with ps; [
          pyrotgfork
          tgcrypto
          python-dotenv
        ]);
      in
      {
        # package
        packages.default = pkgs.stdenv.mkDerivation {
          pname = "relay-telegram-bot";
          version = "1.0.0";
          src = ./.;

          nativeBuildInputs = [ pkgs.makeWrapper ];

          installPhase = ''
            mkdir -p $out/share/relay-telegram-bot
            cp main.py config.py db.py funcs.py $out/share/relay-telegram-bot/

            makeWrapper ${pythonEnv}/bin/python $out/bin/relay-telegram-bot \
              --add-flags "$out/share/relay-telegram-bot/main.py" \
              --run 'if [ -f "$PWD/.env" ]; then set -a; source "$PWD/.env"; set +a; fi'
          '';
        };

        devShells.default = pkgs.mkShell {
          packages = with pkgs; [
            pythonEnv # python3, pyrogram, tgcrypto, dotenv
            basedpyright
            ruff
          ];
        };
      })
    );
}
