#!/usr/bin/env python3

from virtual_gamepad.mapper import KeyMapper

def test_number_keys():
    print("Testing D-pad number key mappings (1,2,3,4)...")

    mapper = KeyMapper('config.yaml')

    test_keys = [
        ('1', 'dpad_left'),
        ('2', 'dpad_up'),
        ('3', 'dpad_down'),
        ('4', 'dpad_right')
    ]

    for key, expected in test_keys:
        print(f"\nTesting key '{key}' -> {expected}")

        # Test key press
        mapping = mapper.get_mapping(key)
        if mapping:
            print(f"  Mapping found: {mapping}")
            if mapping['control'] == expected:
                print(f"  ✓ Correct mapping to {expected}")
            else:
                print(f"  ✗ Wrong mapping: expected {expected}, got {mapping['control']}")
        else:
            print(f"  ✗ No mapping found for key '{key}'")

    print("\nTest complete!")

if __name__ == "__main__":
    test_number_keys()