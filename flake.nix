{
  description = "Material You themes for GRUB and Plymouth";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { nixpkgs, ... }:
    let
      themes = import ./packages.nix { pkgs = nixpkgs.legacyPackages.x86_64-linux; };
    in
    {
      packages.x86_64-linux = themes;
      checks.x86_64-linux = { inherit (themes) grub-theme plymouth-theme; };
      nixosModules.default = import ./nixos;
    };
}
