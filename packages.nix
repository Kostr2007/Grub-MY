{ pkgs }:

let
  python = pkgs.python3.withPackages (ps: [ ps.pillow ]);
in
rec {
  grub-theme = pkgs.stdenvNoCC.mkDerivation {
    pname = "grub-my-theme";
    version = "1.0.0";
    src = ./grub;
    nativeBuildInputs = [
      python
      pkgs.grub2
    ];
    dontBuild = true;

    installPhase = ''
      runHook preInstall
      themeDir="$out/share/grub/themes/grub-my"
      mkdir -p "$themeDir/fonts"
      install -m644 theme.txt "$themeDir/theme.txt"
      install -Dm644 Inter-OFL.txt "$out/share/licenses/grub-my/Inter-OFL.txt"
      font=${pkgs.inter}/share/fonts/truetype/InterVariable.ttf
      python3 make-assets.py "$themeDir" "$font"

      range=0x20-0x24f,0x400-0x52f,0x2000-0x206f,0x2190-0x21ff
      grub-mkfont -n 'Grub MY' -r "$range" -s 19 -o "$themeDir/fonts/menu.pf2" "$font"
      grub-mkfont -n 'Grub MY' -r "$range" -s 14 -o "$themeDir/fonts/caption.pf2" "$font"
      grub-mkfont -n 'Grub MY' -r "$range" -s 40 -b -o "$themeDir/fonts/title.pf2" "$font"
      runHook postInstall
    '';
  };

  plymouth-theme = pkgs.stdenvNoCC.mkDerivation {
    pname = "grub-my-plymouth-theme";
    version = "1.0.0";
    src = ./plymouth;
    nativeBuildInputs = [ python ];
    dontBuild = true;

    installPhase = ''
      runHook preInstall
      themeDir="$out/share/plymouth/themes/grub-my"
      mkdir -p "$themeDir"
      install -m644 grub-my.script "$themeDir/grub-my.script"
      substitute grub-my.plymouth.in "$themeDir/grub-my.plymouth" --subst-var-by themeDir "$themeDir"
      python3 make-assets.py "$themeDir"
      runHook postInstall
    '';
  };

  default = pkgs.symlinkJoin {
    name = "grub-my";
    paths = [
      grub-theme
      plymouth-theme
    ];
  };
}
