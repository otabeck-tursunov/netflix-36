from rest_framework.serializers import ModelSerializer
from rest_framework import serializers
from .models import *


class ActorSerializer(ModelSerializer):
    class Meta:
        model = Actor
        fields = '__all__'


class MovieSerializer(ModelSerializer):
    class Meta:
        model = Movie
        fields = '__all__'


class MovieSafeSerializer(ModelSerializer):
    actors = serializers.SerializerMethodField()

    def get_actors(self, movie):
        actors = movie.actors.all().values_list('name', flat=True)
        return actors

    class Meta:
        model = Movie
        fields = '__all__'
