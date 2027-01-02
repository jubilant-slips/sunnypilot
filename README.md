# Test branch: openpilot speed control for the 2019 Subaru Outback 2.5i

sunnypilot with openpilot longitudinal control for a pre-global Subaru, while EyeSight's emergency braking stays on.

> [!CAUTION]
> **Not ready for others yet.** The speed control has only been driven for about 45 minutes in its current form, on one car. The higher steering limit hasn't been driven together with it. Please don't install it until this note is gone.

> [!WARNING]
> **If the comma goes dark while cruise is on, brake straight away.** EyeSight takes over and speeds up to its own set speed. Braking turns cruise off. Check that the comma's cable is firmly seated before every drive, and never unplug it while driving.

## Is it for my car?

| Car | What you get |
| --- | --- |
| 2019 Outback 2.5i with engine firmware `\xc4"@0\x07` | Everything below |
| Other 2018-19 Outbacks | Only a new steering tune, the higher steering limit, the steering fault check and the speed reading fix |
| 2015-17 Outback, 2015-18 Legacy, 2017-18 Forester | Only the speed reading fix. Use normal sunnypilot |
| Any other car | Nothing from this branch. Use normal sunnypilot |

It needs a comma 3X or comma four. It has only been developed on one car.

## Install

> [!CAUTION]
> **Uninstalling erases everything on the comma,** including drives that haven't been uploaded, and all settings. Upload or copy what you want to keep first. To keep it all on the device, use the SSH steps below instead.

1. Park, with Wi-Fi. Go to **Settings > Software > Uninstall**.
2. On the setup screen, choose **Custom Software** and enter:

   ```
   install.sunnypilot.ai/fork/jubilant-slips/subaru-preglobal-test
   ```

3. Stay parked until it has finished building. The first start can take a while.

To go back, uninstall and install your usual version. This erases the comma again.

<details>
<summary>Keep your drives and settings, or if that address doesn't work: install over SSH</summary>

This needs sunnypilot or openpilot already installed, with SSH turned on. It only replaces the software. Run these on the comma while parked, one at a time, and stop if one fails:

```bash
export GIT_LFS_SKIP_SMUDGE=1
```

```bash
cd /data && git -c submodule.tinygrad.update=none clone --depth=1 --recurse-submodules -b subaru-preglobal-test https://github.com/jubilant-slips/sunnypilot.git tmppilot
```

```bash
cd /data/tmppilot && git -c 'remote.origin.fetch=^refs/heads/*' submodule update --init --depth 1 -- tinygrad_repo && git submodule update --init && ./tools/lfs.sh pull
```

```bash
cd /data && mv openpilot openpilot.backup && mv tmppilot openpilot && sudo reboot
```

To go back:

```bash
cd /data && mv openpilot openpilot.test && mv openpilot.backup openpilot && sudo reboot
```

</details>

## Settings

All are off by default and can only be changed with the car off.

| Setting | Where | What it does |
| --- | --- | --- |
| Alpha longitudinal | Developer | openpilot controls speed instead of EyeSight. If it isn't there after the car has been started once, your engine isn't covered |
| Keep EyeSight Cruise Off | Vehicle | **Recommended.** EyeSight asks for less gas if the comma loses power. It limits the problem, it doesn't solve it |
| Set Speeds Below 20 mph | Vehicle | Set speeds down to 5 mph. **Leave it off,** unless you are on an empty road with a foot over the brake |

The comma four has no Vehicle page. There, these two are in sunnylink.

## Steering limit

On 2018-19 Outbacks, openpilot can steer with a torque of up to 2243 instead of 2047, for tighter turns. It is always on.

- One 2019 Outback had about 2.3 hours of openpilot steering with this limit and no fault. It only went above 2047 for 30 seconds, never above 40 mph.
- The same car's steering stopped following openpilot until a restart when a test went past about 2500. **If you get a steering fault,** steer yourself, stop somewhere safe and restart the car. Then stop using this branch.
- If you set your own Lateral Acceleration Factor, raise it by 10%. The built-in one went from 1.8 to 1.97. Leave Friction as it is.

## EyeSight fault alert

With Alpha longitudinal on, if EyeSight reports a fault, the comma shows **Radar Error: Restart the Car**, keeps steering and speed control for 3 seconds, then turns both off. **Take over as soon as you see it.** No drive log shows the car still braking for openpilot after an EyeSight fault.

If the steering faults at the same time or during those 3 seconds, you see **LKAS Fault** instead and both turn off at once.

## First drive

1. Start with 20 minutes on roads you know, with a set speed of 25 mph or more.
2. Check that braking and the cancel button turn cruise off.
3. **Stop using it if** there is any fault or new warning light, the car surges or brakes when it shouldn't, cruise turns itself off, or the dash and the comma show different set speeds.

Don't drive at anything to test emergency braking.

## The code

| Part | Pull request |
| --- | --- |
| Speed reading fix | [sunnypilot/opendbc#640](https://github.com/sunnypilot/opendbc/pull/640) |
| Safety | [sunnypilot/opendbc#623](https://github.com/sunnypilot/opendbc/pull/623) |
| Speed control | [sunnypilot/opendbc#624](https://github.com/sunnypilot/opendbc/pull/624) |
| Steering tune | [sunnypilot/opendbc#625](https://github.com/sunnypilot/opendbc/pull/625) |
| Higher steering limit | [subaru-outback-2018-torque-2243](https://github.com/jubilant-slips/opendbc/tree/subaru-outback-2018-torque-2243) |
| Steering fault check | [subaru-preglobal-steer-fault](https://github.com/jubilant-slips/opendbc/tree/subaru-preglobal-steer-fault) |
| Keep EyeSight Cruise Off | [jubilant-slips/opendbc#2](https://github.com/jubilant-slips/opendbc/pull/2) |
| Set Speeds Below 20 mph | [jubilant-slips/opendbc#1](https://github.com/jubilant-slips/opendbc/pull/1) |
| EyeSight fault alert | [jubilant-slips/opendbc#4](https://github.com/jubilant-slips/opendbc/pull/4) |
| No false Controls Mismatch at startup | [claude/trusting-allen-1o9sj1](https://github.com/jubilant-slips/sunnypilot/tree/claude/trusting-allen-1o9sj1) |

Based on work by mpurnell1 and nathanakalish. This is a personal test branch, not an official sunnypilot release.

---

The rest of this page is sunnypilot's own README.

![](https://user-images.githubusercontent.com/47793918/233812617-beab2e71-57b9-479e-8bff-c3931347ca40.png)

## 🌞 What is sunnypilot?
[sunnypilot](https://github.com/sunnyhaibin/sunnypilot) is a fork of comma.ai's openpilot, an open source driver assistance system. sunnypilot offers the user a unique driving experience for over 300+ supported car makes and models with modified behaviors of driving assist engagements. sunnypilot complies with comma.ai's safety rules as accurately as possible.

## 💭 Join our Community Forum
Join the official sunnypilot community forum to stay up to date with all the latest features and be a part of shaping the future of sunnypilot!
* https://community.sunnypilot.ai/

## Documentation
https://docs.sunnypilot.ai/ is your one stop shop for everything from features to installation to FAQ about the sunnypilot

## 🚘 Running on a dedicated device in a car
First, check out this list of items you'll need to [get started](https://community.sunnypilot.ai/t/getting-started-using-sunnypilot-in-your-supported-car/251).

## Installation
Next, refer to the sunnypilot community forum for [installation instructions](https://community.sunnypilot.ai/t/read-before-installing-sunnypilot/254), as well as a complete list of [Recommended Branch Installations](https://community.sunnypilot.ai/t/recommended-branch-installations/235).

## 🎆 Pull Requests
We welcome both pull requests and issues on GitHub. Bug fixes are encouraged.

Pull requests should be against the most current `master` branch.

## 📊 User Data

By default, sunnypilot uploads the driving data to comma servers. You can also access your data through [comma connect](https://connect.comma.ai/).

sunnypilot is open source software. The user is free to disable data collection if they wish to do so.

sunnypilot logs the road-facing camera, CAN, GPS, IMU, magnetometer, thermal sensors, crashes, and operating system logs.
The driver-facing camera and microphone are only logged if you explicitly opt-in in settings.

By using this software, you understand that use of this software or its related services will generate certain types of user data, which may be logged and stored at the sole discretion of comma. By accepting this agreement, you grant an irrevocable, perpetual, worldwide right to comma for the use of this data.

## Licensing

sunnypilot is released under the [MIT License](LICENSE). This repository includes original work as well as significant portions of code derived from [openpilot by comma.ai](https://github.com/commaai/openpilot), which is also released under the MIT license with additional disclaimers.

The original openpilot license notice, including comma.ai’s indemnification and alpha software disclaimer, is reproduced below as required:

> openpilot is released under the MIT license. Some parts of the software are released under other licenses as specified.
>
> Any user of this software shall indemnify and hold harmless Comma.ai, Inc. and its directors, officers, employees, agents, stockholders, affiliates, subcontractors and customers from and against all allegations, claims, actions, suits, demands, damages, liabilities, obligations, losses, settlements, judgments, costs and expenses (including without limitation attorneys’ fees and costs) which arise out of, relate to or result from any use of this software by user.
>
> **THIS IS ALPHA QUALITY SOFTWARE FOR RESEARCH PURPOSES ONLY. THIS IS NOT A PRODUCT.
> YOU ARE RESPONSIBLE FOR COMPLYING WITH LOCAL LAWS AND REGULATIONS.
> NO WARRANTY EXPRESSED OR IMPLIED.**

For full license terms, please see the [`LICENSE`](LICENSE) file.

## 💰 Support sunnypilot
If you find any of the features useful, consider becoming a [sponsor on GitHub](https://github.com/sponsors/sunnyhaibin) to support future feature development and improvements.


By becoming a sponsor, you will gain access to exclusive content, early access to new features, and the opportunity to directly influence the project's development.


<h3>GitHub Sponsor</h3>

<a href="https://github.com/sponsors/sunnyhaibin">
  <img src="https://user-images.githubusercontent.com/47793918/244135584-9800acbd-69fd-4b2b-bec9-e5fa2d85c817.png" alt="Become a Sponsor" width="300" style="max-width: 100%; height: auto;">
</a>
<br>

<h3>PayPal</h3>

<a href="https://paypal.me/sunnyhaibin0850" target="_blank">
<img src="https://www.paypalobjects.com/en_US/i/btn/btn_donateCC_LG.gif" alt="PayPal this" title="PayPal - The safer, easier way to pay online!" border="0" />
</a>
<br></br>

Your continuous love and support are greatly appreciated! Enjoy 🥰

<span>-</span> Jason, Founder of sunnypilot
