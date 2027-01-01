# Home Assistant App: Coder VS code-server

[![Release][release-shield]][release] ![Project Stage][project-stage-shield] ![Project Maintenance][maintenance-shield]

Visual Studio Code, accessible through the browser.

## About

This app runs Visual Studio Code, allowing you to edit your Home Assistant
configuration straight from the web browser and can be embedded straight
into the Home Assistant frontend UI.

Visual Studio Code runs as a remote server using `code-server`, and is a
fully fledged VSCode experience.

The app has the Home Assistant, MDI icons and YAML extensions pre-installed
and pre-configured right out of the box. This means that auto-completion works
instantly, without the need for configuring anything.

This is an unofficial community app. It is not affiliated with or endorsed by
Coder or Microsoft.

![Coder VS code-server in the Home Assistant Frontend][screenshot]

## WARNING! THIS IS AN EDGE VERSION!

Edge versions are built from the latest development version of this app.

- They may not work at all.
- They might stop working at any time.
- They could have a negative impact on your system.

They are meant for developers, and for anybody willing to test upcoming
features. Otherwise, install "Coder VS code-server" without "(edge)" in its
name. It is a separate app, with its own user settings and extensions. Both open
the same Home Assistant configuration, including its workspace settings.

[maintenance-shield]: https://img.shields.io/badge/maintained-yes-brightgreen.svg
[project-stage-shield]: https://img.shields.io/badge/project%20stage-production%20ready-brightgreen.svg
[release-shield]: https://img.shields.io/badge/version-b4b9fb6-blue.svg
[release]: https://github.com/blowndotnet/app-code-server/tree/b4b9fb6
[screenshot]: https://github.com/blowndotnet/app-code-server/raw/main/images/screenshot.png
