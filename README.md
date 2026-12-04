![Material You / Экран загрузки](docs/material-you-suite.svg)

# Grub-MY

> **Экран загрузки** · Две согласованные темы: меню GRUB и заставка Plymouth.

[Запись загрузки в UEFI-виртуальной машине](#запись-загрузки-в-uefi-виртуальной-машине) · [Подключение в NixOS](#подключение-в-nixos) · [Сборка](#сборка) · [Карта проекта](docs/PROJECT-MAP.md)

Темы Material You для меню GRUB и заставки Plymouth. У них общая тёмная палитра и геометрические формы. GRUB отображает штатные пункты загрузчика, в том числе поколения NixOS. Фон отрисовывается в 2560×1440 и сохраняет пропорции в режиме 4:3. После запуска ядра фигуры мягко расходятся и переходят в спокойный цикл ожидания. При выключении движение завершается статичным кадром.

Plymouth выводит системные сообщения и принимает запросы на ввод, включая пароль для зашифрованного диска. **Esc** во время заставки переключает её на подробный вывод загрузки.

## Запись загрузки в UEFI-виртуальной машине

![Меню GRUB с выбранным пунктом NixOS в 2560×1440](docs/grub.png)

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

Для собственной сборки GRUB 2.14 есть [патч сохранения кадра меню](grub/keep-boot-frame.patch). Он включается переменной `grub_my_keep_boot_frame` в конфигурации GRUB и действует после успешной инициализации графического меню. Сообщения об ошибке и запуск резервного пункта по-прежнему видны. NixOS-модуль тем использует штатный GRUB.

## Сборка

```sh
nix flake check
nix build .#grub-theme .#plymouth-theme
```

Пакеты для `x86_64-linux` устанавливают темы в `share/grub/themes/grub-my` и `share/plymouth/themes/grub-my`. PNG генерируются при сборке. Для меню используется Inter под [SIL Open Font License](grub/Inter-OFL.txt).

## Экосистема Material You

Связанные части рабочего стола, которые можно подключать отдельно.

[Wallpaper-MY](https://github.com/Kostr2007/Wallpaper-MY) · генератор обоев  
[Material-You-Terminal](https://github.com/Kostr2007/Material-You-Terminal) · палитра терминала  
[Wallpaper-Parallax-i3](https://github.com/Kostr2007/Wallpaper-Parallax-i3) · движение обоев
