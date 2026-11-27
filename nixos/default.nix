{
  config,
  lib,
  pkgs,
  ...
}:

let
  cfg = config.boot.grubMy;
  themes = import ../packages.nix { inherit pkgs; };
in
{
  options.boot.grubMy = {
    grub.enable = lib.mkEnableOption "the Grub-MY graphical menu";
    plymouth.enable = lib.mkEnableOption "the Grub-MY Plymouth boot splash";
  };

  config = lib.mkMerge [
    (lib.mkIf cfg.grub.enable {
      assertions = [
        {
          assertion = config.boot.loader.grub.enable;
          message = "boot.grubMy.grub.enable requires a configured boot.loader.grub.";
        }
      ];

      boot.loader.grub = {
        theme = lib.mkDefault "${themes.grub-theme}/share/grub/themes/grub-my";
        gfxmodeEfi = lib.mkDefault "1920x1080,1600x900,1280x720,1024x768,auto";
      };
    })

    (lib.mkIf cfg.plymouth.enable {
      boot = {
        consoleLogLevel = lib.mkDefault 3;
        kernelParams = [ "quiet" ];
        plymouth = {
          enable = true;
          theme = lib.mkDefault "grub-my";
          themePackages = [ themes.plymouth-theme ];
        };
      };
    })
  ];
}
