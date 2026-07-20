🌐 **Language / Ngôn ngữ:** **English** | [Tiếng Việt (README.md)](README.md)

# iOS Version Lookup via iBoot Tool

An automated tool designed to extract iBoot data from a locally saved archive of The Apple Wiki, match it against real-time device hardware metrics over a USB connection, and pinpoint the exact retail iOS/iPadOS version.

## Operational Workflow

The system operates via two independent and specialized execution phases:
1. **Parser:** Reads and parses a local `index.html` file to build a structured mapping dataset saved as `iboot_mapping.json`.
2. **Lookup:** Interfaces with the device via `irecovery` over USB, extracts core hardware parameters, and references the local mapping database to print the exact matching retail iOS version.

---

## Installation & Usage Guide

### Step 1: Initialize the Host Environment
Ensure your development computer (macOS/Linux) has Python 3 and the necessary bootloader communication utilities configured.

```bash
# Install required Python dependencies
pip install beautifulsoup4

# Install the irecovery CLI toolkit (Recommended for macOS via Homebrew)
brew install libirecovery
```

### Step 2: Download & Parse The Apple Wiki Database
Due to advanced Web Application Firewall (WAF) restrictions on The Apple Wiki that block automated scrapers, you must supply the index page manually:

1. Navigate to the official database page using your browser: [The Apple Wiki - iBoot Bootloader](https://theapplewiki.com/wiki/IBoot_(Bootloader)#iOS/iPadOS_(iPad,_iPhone,_iPod_touch))
2. Save the webpage raw content by pressing `Cmd + S` (macOS) or `Ctrl + S` (Windows). Ensure the output file is named exactly **`index.html`**.
3. Move the downloaded `index.html` file directly into the **root directory** of this script repository.
4. Execute the structural parser to generate your JSON relational database:
   ```bash
   python3 get.py
   ```
   *Upon successful execution, the relational database `iboot_mapping.json` will automatically be generated in the same directory.*

### Step 3: Run Real-Time Device Verification (Lookup)
1. Hook your iPhone or iPad up to the computer using a reliable USB data cable.
2. Manually put your connected device into **Recovery Mode**.
3. Wait until the device successfully stabilizes on the Recovery Mode interface (indicated by the computer/cable graphics on screen).
4. Initiate the live forensic tracking and mapping command:
   ```bash
   python3 lookup_ios.py
   ```

---

## Target Output Format

Once `lookup_ios.py` processes the connected USB descriptor stream, it will cleanly format the hardware and software properties exactly like this:

```text
Serial Number : 
ECID          : 
CPID          : 
iBoot Version : 
Build Style   : 
iOS Version.  : 
Build Number  : 
```

---

## Integrated Safety & Logic Protections
* **Fuzzy Matching:** Automatically strips localized fork identifiers (such as `~2` or `~12`) from the wiki's iBoot database strings to prevent false mismatches against clean production hardware payloads.
* **Release Filter:** If the target device specifies a `RELEASE` build style, the lookup tool instantly flags and discards all non-production variants (Beta, Release Candidate (RC), or Developer Previews) from the results.
* **Anti-Hang Protection:** Employs an asynchronous process interruption loop to pull critical details out of the interactive `-s` console without locking the terminal session or forcing a hardware reboot cycle.

---

## ⚠️ Troubleshooting & Error Handling

### 1. Error: `Error: Failed to capture iBoot information...`
* **Root Cause:** The host machine lacks USB controller access permissions, or the physical cable link is intermittent.
* **Mitigation:** Unplug and re-insert the USB cable. Ensure you click **Allow** on the macOS desktop prompt when asked to permit the hardware accessory connection. Verify that the device is sitting fully inside Recovery Mode.

### 2. Error: `Error: Missing 'iboot_mapping.json' file`
* **Root Cause:** You did not execute the initial data parser, or your source wiki dump file was saved with an incorrect filename.
* **Mitigation:** Ensure your localized Apple Wiki document is named exactly `index.html` (be careful with hidden extensions like `index.html.txt`). Run `python3 get.py` once to build the dependencies before performing lookups.

### 3. Error: `Successfully parsed 0 records...`
* **Root Cause:** The downloaded `index.html` is blank, corrupted, or The Apple Wiki engine underwent a breaking global stylesheet transformation.
* **Mitigation:** Open your local `index.html` inside a standard browser to confirm the iBoot matrix tables populate correctly. Redownload the webpage choosing "Webpage, HTML Only" from your browser's saving options.

### 4. `iOS Version` and `Build Number` fields return blank values
* **Root Cause:** The targeted hardware runs a highly recent iBoot build that has not been cataloged by the open-source community on the wiki yet.
* **Mitigation:** The application will still successfully deliver your exact Serial, ECID, and CPID properties. For the operating system values, you must wait for the wiki maintainers to log the new build identifiers, then pull down an updated `index.html` to sync your local environment.
