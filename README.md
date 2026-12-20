# Photo AI Sorter
Sort your photos using computer vision right on local on your computer

## Setting up the environment
Create a virtual environment in your terminal using the following command:
```bash
python3 -m venv .venv
```

The `requirements.txt` file contains all the dependencies; install them using the following command:
```bash
pip install -r requirements.txt
```

## How to use
In `settings.json`, specify the path to your folder containing all unsorted photos under the “unsorted_photos_folder” key, and
specify the path to the folder where you want to copy the sorted photos under the “sorted_photos_folder” key.
The remaining settings are experimental. If you are an experienced user or developer, you can try them out.

In `folders.json`, specify the folder names under their respective keys and descriptions of the folders that will be created in your folder for sorted photos, the path to which you specified in the “sorted_photos_folder” key.
Example:
```json
{
  “Nature”: “a landscape photo of nature: mountains, forest, lake, sea, or sky”,
  “People”: “a photo of people, a portrait, or a group of friends”,
  “Food”: “a photo of food, a meal, or a drink”
}
```
