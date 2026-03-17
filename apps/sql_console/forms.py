from django import forms


class SQLQueryForm(forms.Form):
    query = forms.CharField(
        label='',
        widget=forms.Textarea(attrs={
            'class': 'form-control font-monospace',
            'rows': 8,
            'placeholder': 'SELECT * FROM employees_employee LIMIT 10;',
            'id': 'sql-query-input',
            'spellcheck': 'false',
            'autocomplete': 'off',
            'autocorrect': 'off',
            'autocapitalize': 'off',
        })
    )
