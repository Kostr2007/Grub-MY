# Grub-MY

Темы Material You для меню GRUB и заставки Plymouth. У них общая тёмная палитра и геометрические формы. GRUB отображает штатные пункты загрузчика, в том числе поколения NixOS. После запуска ядра Plymouth показывает движение фигур, выводит системные сообщения и принимает запросы на ввод, включая пароль для зашифрованного диска. **Esc** во время заставки переключает её на подробный вывод загрузки.

## Запись загрузки в UEFI-виртуальной машине

![Меню GRUB с выбранным пунктом NixOS](docs/grub.png)

![Анимация геометрических фигур в Plymouth](docs/plymouth.gif)

## Подключение в NixOS

Добавьте вход в системный `flake.nix`.

```nix
inputs.grub-my = {
  url = "github:Kostr2007/Grub-MY";
  inputs.nixpkgs.follows = "nixpkgs";
};
```

Доступ к темам даёт `inputs.grub-my.nixosModules.default`. После импорта модуля можно включить Plymouth с любым загрузчиком.

```nix
{
  imports = [ inputs.grub-my.nixosModules.default ];
  boot.grubMy.plymouth.enable = true;
}
```

На системе, где GRUB уже настроен, включите `boot.grubMy.grub.enable = true;`. Выбор диска, EFI-режима и лимита поколений остаётся в `boot.loader.grub`. Переход на GRUB при включённом Secure Boot требует EFI-образа и цепочки загрузки, которым доверяет прошивка. [Руководство GNU GRUB по Secure Boot](https://www.gnu.org/software/grub/manual/grub/html_node/UEFI-secure-boot-and-shim-support.html)

## Сборка

```sh
nix flake check
nix build .#grub-theme .#plymouth-theme
```

Пакеты для `x86_64-linux` устанавливают темы в `share/grub/themes/grub-my` и `share/plymouth/themes/grub-my`. PNG генерируются при сборке. Для меню используется Inter под [SIL Open Font License](grub/Inter-OFL.txt).
