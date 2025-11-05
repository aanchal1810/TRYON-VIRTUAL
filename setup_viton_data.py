import os
import shutil
from PIL import Image

def setup_viton_dataset():
    """
    Organize VITON dataset for training
    """
    print("\n" + "="*60)
    print("Setting Up VITON Dataset")
    print("="*60 + "\n")
    
    # Check if dataset was downloaded
    if not os.path.exists('viton_data'):
        print("ERROR: viton_data folder not found!")
        print("\nPlease run:")
        print("  kaggle datasets download -d marquis03/high-resolution-viton-zalando-dataset")
        print("  unzip high-resolution-viton-zalando-dataset.zip -d viton_data")
        return
    
    # Create training folders
    os.makedirs("training_data/person", exist_ok=True)
    os.makedirs("training_data/garment", exist_ok=True)
    os.makedirs("training_data/ground_truth", exist_ok=True)
    
    # VITON dataset structure (adjust paths based on actual structure)
    # Common structures:
    # - train/image/ (person images)
    # - train/cloth/ (garment images)
    # - train/image-parse/ (segmentation)
    
    # Find the actual folders
    viton_folders = []
    for root, dirs, files in os.walk('viton_data'):
        viton_folders.extend(dirs)
        break
    
    print("Found folders in viton_data:")
    for folder in viton_folders:
        print(f"  - {folder}")
    
    # Try common VITON folder structures
    possible_structures = [
        {
            'person': 'viton_data/train/image',
            'garment': 'viton_data/train/cloth',
            'gt': 'viton_data/train/image'  # Using person as GT for now
        },
        {
            'person': 'viton_data/images',
            'garment': 'viton_data/clothes',
            'gt': 'viton_data/images'
        },
        {
            'person': 'viton_data/test/image',
            'garment': 'viton_data/test/cloth',
            'gt': 'viton_data/test/image'
        }
    ]
    
    found_structure = None
    for structure in possible_structures:
        if os.path.exists(structure['person']):
            found_structure = structure
            print(f"\n✓ Found dataset structure!")
            break
    
    if found_structure is None:
        print("\n⚠ Could not auto-detect folder structure")
        print("\nPlease manually check viton_data/ folder structure")
        print("and update the paths in this script\n")
        
        # List what we found
        print("Contents of viton_data/:")
        for item in os.listdir('viton_data'):
            item_path = os.path.join('viton_data', item)
            if os.path.isdir(item_path):
                print(f"  [DIR]  {item}")
                # Show subdirectories
                try:
                    subitems = os.listdir(item_path)[:5]
                    for subitem in subitems:
                        print(f"         └─ {subitem}")
                except:
                    pass
            else:
                print(f"  [FILE] {item}")
        return
    
    # Copy files to training folders
    print("\nCopying files to training_data/...\n")
    
    person_dir = found_structure['person']
    garment_dir = found_structure['garment']
    gt_dir = found_structure['gt']
    
    person_files = [f for f in os.listdir(person_dir) if f.endswith(('.jpg', '.png'))]
    
    count = 0
    max_samples = 100  # Limit to first 100 samples for faster training
    
    for i, filename in enumerate(person_files[:max_samples]):
        try:
            # Person image
            person_src = os.path.join(person_dir, filename)
            person_dst = os.path.join("training_data/person", f"{i+1:03d}.jpg")
            
            # Try to find matching garment
            # VITON usually has matching filenames or uses a pairing file
            garment_filename = filename  # Try same filename first
            garment_src = os.path.join(garment_dir, garment_filename)
            
            if not os.path.exists(garment_src):
                # Try with different extension
                base_name = os.path.splitext(filename)[0]
                garment_filename = base_name + '.jpg'
                garment_src = os.path.join(garment_dir, garment_filename)
            
            if not os.path.exists(garment_src):
                continue  # Skip if no matching garment
            
            garment_dst = os.path.join("training_data/garment", f"{i+1:03d}.jpg")
            
            # Ground truth (use person image for now)
            gt_src = os.path.join(gt_dir, filename)
            gt_dst = os.path.join("training_data/ground_truth", f"{i+1:03d}.jpg")
            
            # Resize and save
            # Person
            img = Image.open(person_src).convert('RGB')
            img = img.resize((512, 768), Image.Resampling.LANCZOS)
            img.save(person_dst)
            
            # Garment
            img = Image.open(garment_src).convert('RGB')
            img = img.resize((512, 768), Image.Resampling.LANCZOS)
            img.save(garment_dst)
            
            # Ground truth
            img = Image.open(gt_src).convert('RGB')
            img = img.resize((512, 768), Image.Resampling.LANCZOS)
            img.save(gt_dst)
            
            count += 1
            if count % 10 == 0:
                print(f"Processed {count} samples...")
        
        except Exception as e:
            print(f"Error processing {filename}: {e}")
            continue
    
    print(f"\n✓ Successfully prepared {count} training samples!")
    print(f"✓ Files saved in training_data/\n")
    
    print("Next steps:")
    print("1. Run: python main.py")
    print("2. Open: http://localhost:8000/docs")
    print("3. POST /api/train (start training)")
    print("4. Wait for training to complete")
    print("5. POST /api/tryon (test virtual try-on)\n")

if __name__ == "__main__":
    setup_viton_dataset()