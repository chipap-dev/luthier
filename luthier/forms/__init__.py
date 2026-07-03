from django import forms

_UNIDADES = [
    ("mm", "Milímetros"),
    ("pulgadas", "Pulgadas"),
]


class LuthierForm(forms.Form):
    tiro = forms.FloatField(
        label="Tiro de cuerda",
        min_value=0.01,
        widget=forms.NumberInput(
            attrs={
                "placeholder": "650",
                "class": "luthier-input",
                "step": "any",
                "inputmode": "decimal",
            }
        ),
        error_messages={"required": "Ingrese el tiro de cuerda."},
    )
    trastes = forms.IntegerField(
        label="Cantidad de trastes",
        min_value=1,
        max_value=36,
        widget=forms.NumberInput(
            attrs={
                "placeholder": "20",
                "class": "luthier-input",
                "inputmode": "numeric",
            }
        ),
        error_messages={"required": "Ingrese la cantidad de trastes."},
    )
    unidad = forms.ChoiceField(
        label="Unidad de medida",
        choices=_UNIDADES,
        widget=forms.RadioSelect(attrs={"class": "luthier-unit-toggle"}),
    )
