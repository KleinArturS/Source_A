class ValidationError(ValueError): pass
def validate_player_action(text):
    cleaned=text.strip()
    if not cleaned: raise ValidationError('Действие не должно быть пустым.')
    if len(cleaned)>1200: raise ValidationError('Действие слишком длинное.')
    return cleaned
