# QR-OTP

# Client installation
Just install APK and follow next

# Server installation

## 1. Install the module
Check requirements and install it. 


### Python PAM installation:
Execute following commands:

	sudo apt update
	sudo apt install libpam-python

### `qrcode` package installation:

	sudo apt update
 	sudo apt install python3-qrcode

## 2. Move qrpam.py
Move `qrpam.py`  to `/lib/security/`

    sudo cp ./qrpam.py /lib/security/

## 3. Configure PAM

Edit `/etc/pam.d/sshd` and add this after `@include common-auth`:

	auth       requisite     pam_python.so qrpam.py

## 4. Configure SSH

Edit `/etc/ssh/sshd_config` and make the following modifications:

	KbdInteractiveAuthentication yes

then restart service and check for errors:

    sudo systemctl restart ssh
    sudo systemctl status ssh       

## 5. Config generation

run generator from repository folder and follow instructions

    python3 generator.py

## Final
If you saw this like:

    Successful, saved at ...
    Goodbye

You are done with it!
