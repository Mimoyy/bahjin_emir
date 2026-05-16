import pickle
import os
import pandas as pd
from django.shortcuts import render, redirect
from .models import Prediction

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Load model and column list saved from the notebook
model        = pickle.load(open(os.path.join(BASE_DIR, 'mushroom_model.pkl'),   'rb'))
model_columns = pickle.load(open(os.path.join(BASE_DIR, 'mushroom_columns.pkl'), 'rb'))

# ─── Human-readable labels for the form ──────────────────────────────────────
ODOR_CHOICES = [
    ('a', 'Almond'),
    ('l', 'Anise'),
    ('c', 'Creosote'),
    ('y', 'Fishy'),
    ('f', 'Foul'),
    ('m', 'Musty'),
    ('n', 'None'),
    ('p', 'Pungent'),
    ('s', 'Spicy'),
]

GILL_COLOR_CHOICES = [
    ('k', 'Black'),
    ('n', 'Brown'),
    ('b', 'Buff'),
    ('h', 'Chocolate'),
    ('g', 'Gray'),
    ('r', 'Green'),
    ('o', 'Orange'),
    ('p', 'Pink'),
    ('u', 'Purple'),
    ('e', 'Red'),
    ('w', 'White'),
    ('y', 'Yellow'),
]

SPORE_COLOR_CHOICES = [
    ('k', 'Black'),
    ('n', 'Brown'),
    ('b', 'Buff'),
    ('h', 'Chocolate'),
    ('r', 'Green'),
    ('o', 'Orange'),
    ('u', 'Purple'),
    ('w', 'White'),
    ('y', 'Yellow'),
]

STALK_SURFACE_CHOICES = [
    ('f', 'Fibrous'),
    ('y', 'Scaly'),
    ('k', 'Silky'),
    ('s', 'Smooth'),
]

STALK_ROOT_CHOICES = [
    ('b', 'Bulbous'),
    ('c', 'Club'),
    ('u', 'Cup'),
    ('e', 'Equal'),
    ('z', 'Rhizomorphs'),
    ('r', 'Rooted'),
    ('b', 'Missing/Unknown'),
]

RING_TYPE_CHOICES = [
    ('c', 'Cobwebby'),
    ('e', 'Evanescent'),
    ('f', 'Flaring'),
    ('l', 'Large'),
    ('n', 'None'),
    ('p', 'Pendant'),
    ('s', 'Sheathing'),
    ('z', 'Zone'),
]

CAP_COLOR_CHOICES = [
    ('n', 'Brown'),
    ('b', 'Buff'),
    ('c', 'Cinnamon'),
    ('g', 'Gray'),
    ('r', 'Green'),
    ('p', 'Pink'),
    ('u', 'Purple'),
    ('e', 'Red'),
    ('w', 'White'),
    ('y', 'Yellow'),
]

BRUISES_CHOICES = [
    ('t', 'Yes — Bruises'),
    ('f', 'No Bruises'),
]
# ─────────────────────────────────────────────────────────────────────────────


def encode_input(raw_input: dict) -> pd.DataFrame:
    """
    Convert raw letter values into a one-hot encoded DataFrame
    that matches exactly the columns the model was trained on.
    """
    df = pd.DataFrame([raw_input])
    df_encoded = pd.get_dummies(df)

    # Add any missing columns (with 0) to match training columns
    for col in model_columns:
        if col not in df_encoded.columns:
            df_encoded[col] = 0

    # Keep only the columns the model knows, in the right order
    df_encoded = df_encoded[model_columns]
    return df_encoded


def index(request):
    context = {
        'odor_choices':          ODOR_CHOICES,
        'gill_color_choices':    GILL_COLOR_CHOICES,
        'spore_color_choices':   SPORE_COLOR_CHOICES,
        'stalk_surface_choices': STALK_SURFACE_CHOICES,
        'stalk_root_choices':    STALK_ROOT_CHOICES,
        'ring_type_choices':     RING_TYPE_CHOICES,
        'cap_color_choices':     CAP_COLOR_CHOICES,
        'bruises_choices':       BRUISES_CHOICES,
    }
    return render(request, 'index.html', context)


def predict(request):
    if request.method == 'POST':
        try:
            raw = {
                'odor':                     request.POST['odor'],
                'gill-color':               request.POST['gill_color'],
                'spore-print-color':        request.POST['spore_print_color'],
                'stalk-surface-above-ring': request.POST['stalk_surface_above_ring'],
                'stalk-root':               request.POST['stalk_root'],
                'ring-type':                request.POST['ring_type'],
                'cap-color':                request.POST['cap_color'],
                'bruises':                  request.POST['bruises'],
            }

            # Human-readable label lookups for display
            label_maps = {
                'odor':          dict(ODOR_CHOICES),
                'gill-color':    dict(GILL_COLOR_CHOICES),
                'spore-print-color': dict(SPORE_COLOR_CHOICES),
                'stalk-surface-above-ring': dict(STALK_SURFACE_CHOICES),
                'stalk-root':    dict(STALK_ROOT_CHOICES),
                'ring-type':     dict(RING_TYPE_CHOICES),
                'cap-color':     dict(CAP_COLOR_CHOICES),
                'bruises':       dict(BRUISES_CHOICES),
            }

            encoded = encode_input(raw)
            prediction = model.predict(encoded)[0]
            result = 'Poisonous' if prediction == 1 else 'Edible'

            # Save to MySQL
            Prediction.objects.create(
                odor                    = raw['odor'],
                gill_color              = raw['gill-color'],
                spore_print_color       = raw['spore-print-color'],
                stalk_surface_above_ring= raw['stalk-surface-above-ring'],
                stalk_root              = raw['stalk-root'],
                ring_type               = raw['ring-type'],
                cap_color               = raw['cap-color'],
                bruises                 = raw['bruises'],
                result                  = result,
            )

            inputs_display = {
                'Odor':                    label_maps['odor'].get(raw['odor'], raw['odor']),
                'Gill Color':              label_maps['gill-color'].get(raw['gill-color'], raw['gill-color']),
                'Spore Print Color':       label_maps['spore-print-color'].get(raw['spore-print-color'], raw['spore-print-color']),
                'Stalk Surface (Above Ring)': label_maps['stalk-surface-above-ring'].get(raw['stalk-surface-above-ring'], raw['stalk-surface-above-ring']),
                'Stalk Root':              label_maps['stalk-root'].get(raw['stalk-root'], raw['stalk-root']),
                'Ring Type':               label_maps['ring-type'].get(raw['ring-type'], raw['ring-type']),
                'Cap Color':               label_maps['cap-color'].get(raw['cap-color'], raw['cap-color']),
                'Bruises':                 label_maps['bruises'].get(raw['bruises'], raw['bruises']),
            }

            return render(request, 'result.html', {
                'result':    result,
                'poisonous': prediction == 1,
                'inputs':    inputs_display,
            })

        except Exception as e:
            return render(request, 'index.html', {
                'error': str(e),
                'odor_choices':          ODOR_CHOICES,
                'gill_color_choices':    GILL_COLOR_CHOICES,
                'spore_color_choices':   SPORE_COLOR_CHOICES,
                'stalk_surface_choices': STALK_SURFACE_CHOICES,
                'stalk_root_choices':    STALK_ROOT_CHOICES,
                'ring_type_choices':     RING_TYPE_CHOICES,
                'cap_color_choices':     CAP_COLOR_CHOICES,
                'bruises_choices':       BRUISES_CHOICES,
            })

    return redirect('index')


def history(request):
    predictions = Prediction.objects.all()[:50]
    return render(request, 'history.html', {'predictions': predictions})