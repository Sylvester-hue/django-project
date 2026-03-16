from django.forms import ModelForm
from .models import Comments, Project
from django import forms    


class ProjectForm(ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'featured_image', 'description', 
                  'demo_link', 'source_link', 'tags']  # Include all fields of the Project model 
        widgets = {
            'tags': forms.CheckboxSelectMultiple(), 
        }

    def __init__(self, *args, **kwargs):
        super(ProjectForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class': 'input'})
class CommentsForm(ModelForm):
    class Meta:
        model = Comments
        fields = ['comments']  # Include all fields of the Comments model
    def __init__(self, *args, **kwargs):
        super(CommentsForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class': 'input'})