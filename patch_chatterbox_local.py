#!/usr/bin/env python3
"""
Chatterbox TTS Watermarker Patch Script
========================================

This script patches the Chatterbox TTS package to handle missing watermarker
dependencies by making the watermarker optional.

Usage:
    python patch_chatterbox_local.py

The script will:
1. Locate your chatterbox installation
2. Apply patches to tts_turbo.py
3. Verify the patches were applied successfully
"""

import sys
from pathlib import Path


def find_chatterbox_installation():
    """Find the installed chatterbox package."""
    try:
        import chatterbox.tts_turbo as t
        turbo_file = Path(t.__file__)
        return turbo_file
    except ImportError:
        print("❌ Error: Chatterbox package not found!")
        print("\nPlease install it first:")
        print("  pip install chatterbox-tts")
        print("  or")
        print('  pip install "chatterbox-tts @ git+https://github.com/devnen/chatterbox-v2.git@master"')
        return None


def backup_file(file_path):
    """Create a backup of the original file."""
    backup_path = file_path.with_suffix('.py.backup')
    if not backup_path.exists():
        import shutil
        shutil.copy2(file_path, backup_path)
        print(f"✅ Created backup: {backup_path}")
        return True
    else:
        print(f"ℹ️  Backup already exists: {backup_path}")
        return False


def apply_patches(turbo_file):
    """Apply patches to fix watermarker issues."""
    print(f"\n📝 Patching: {turbo_file}")
    
    # Read the file
    content = turbo_file.read_text(encoding='utf-8')
    
    # Patch 1: Fix watermarker initialization in __init__
    old_init = "        self.watermarker = perth.PerthImplicitWatermarker()"
    new_init = """        try:
            self.watermarker = perth.PerthImplicitWatermarker() if perth.PerthImplicitWatermarker is not None else None
        except (TypeError, AttributeError):
            print("Warning: Watermarker not available, skipping...")
            self.watermarker = None"""
    
    # Patch 2: Fix watermark application in generate method
    old_watermark = "        watermarked_wav = self.watermarker.apply_watermark(wav, sample_rate=self.sr)"
    new_watermark = """        if self.watermarker is not None:
            watermarked_wav = self.watermarker.apply_watermark(wav, sample_rate=self.sr)
        else:
            watermarked_wav = wav"""
    
    patches_applied = 0
    
    # Apply patch 1
    if old_init in content:
        content = content.replace(old_init, new_init)
        print("✅ Patched watermarker initialization")
        patches_applied += 1
    else:
        if "self.watermarker = None" in content or "try:" in content and "PerthImplicitWatermarker" in content:
            print("ℹ️  Init pattern not found - likely already patched")
        else:
            print("⚠️  Warning: Init pattern not found - file structure may have changed")
    
    # Apply patch 2
    if old_watermark in content:
        content = content.replace(old_watermark, new_watermark)
        print("✅ Patched watermark application in generate()")
        patches_applied += 1
    else:
        if "if self.watermarker is not None:" in content:
            print("ℹ️  Watermark apply pattern not found - likely already patched")
        else:
            print("⚠️  Warning: Watermark apply pattern not found - file structure may have changed")
    
    return content, patches_applied


def verify_patches(content):
    """Verify that patches were applied correctly."""
    print("\n🔍 Verifying patches...")
    
    checks = {
        "Watermarker initialization check": "self.watermarker = None" in content,
        "Watermarker guard check": "if self.watermarker is not None:" in content,
        "Try-except wrapper": "except (TypeError, AttributeError):" in content,
    }
    
    all_good = True
    for check_name, result in checks.items():
        status = "✅" if result else "❌"
        print(f"  {status} {check_name}")
        if not result:
            all_good = False
    
    return all_good


def main():
    print("=" * 70)
    print("Chatterbox TTS Watermarker Patch Script")
    print("=" * 70)
    
    # Find installation
    print("\n🔍 Locating Chatterbox installation...")
    turbo_file = find_chatterbox_installation()
    
    if turbo_file is None:
        return 1
    
    print(f"✅ Found: {turbo_file}")
    
    # Backup
    print("\n💾 Creating backup...")
    backup_file(turbo_file)
    
    # Apply patches
    print("\n🔧 Applying patches...")
    content, patches_applied = apply_patches(turbo_file)
    
    if patches_applied > 0:
        # Verify
        if verify_patches(content):
            # Write changes
            print("\n💾 Writing patched file...")
            turbo_file.write_text(content, encoding='utf-8')
            print(f"✅ Successfully applied {patches_applied} patch(es)")
            
            print("\n" + "=" * 70)
            print("✅ PATCHING COMPLETE!")
            print("=" * 70)
            print("\nYou can now restart your Chatterbox server.")
            print("\nIf you need to restore the original:")
            print(f"  Copy: {turbo_file.with_suffix('.py.backup')}")
            print(f"  To:   {turbo_file}")
            
            return 0
        else:
            print("\n❌ Patch verification failed!")
            print("The file may not have been patched correctly.")
            return 1
    else:
        print("\n" + "=" * 70)
        print("ℹ️  NO PATCHES APPLIED")
        print("=" * 70)
        print("\nReasons this might happen:")
        print("  1. File is already patched")
        print("  2. Chatterbox package structure has changed")
        print("  3. You're using a version that doesn't need patching")
        
        # Still verify
        if verify_patches(content):
            print("\n✅ Verification shows the file is already patched!")
            print("You should be good to go.")
            return 0
        else:
            print("\n⚠️  File doesn't appear to be patched.")
            print("Manual intervention may be required.")
            return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
