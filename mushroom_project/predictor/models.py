from django.db import models

class Prediction(models.Model):
    # Input fields
    odor                    = models.CharField(max_length=30)
    gill_color              = models.CharField(max_length=30)
    spore_print_color       = models.CharField(max_length=30)
    stalk_surface_above_ring = models.CharField(max_length=30)
    stalk_root              = models.CharField(max_length=30)
    ring_type               = models.CharField(max_length=30)
    cap_color               = models.CharField(max_length=30)
    bruises                 = models.CharField(max_length=10)

    # Result
    result                  = models.CharField(max_length=20)  # Edible / Poisonous
    created_at              = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'#{self.id} — {self.result} ({self.odor} odor)'

    class Meta:
        ordering = ['-created_at']