import django_filters
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend, FilterSet

from .models import *
from .serializers import *


class ActorsPagination(PageNumberPagination):
    page_size = 8
    page_size_query_param = 'size'
    # page_query_param = 'sahifa'
    max_page_size = 100


class CountryFilterSet(FilterSet):
    end_word = django_filters.CharFilter(field_name='country', lookup_expr='endswith')
    gender = django_filters.CharFilter(field_name='gender', lookup_expr='icontains')

    class Meta:
        model = Actor
        fields = ['gender', 'country']


class ActorModelViewSet(ModelViewSet):
    queryset = Actor.objects.all()
    serializer_class = ActorSerializer
    pagination_class = ActorsPagination
    filter_backends = (SearchFilter, OrderingFilter, DjangoFilterBackend)
    search_fields = ('name',)
    ordering_fields = ('name', 'birth_year')
    # filterset_fields = ('gender', 'country')
    filterset_class = CountryFilterSet

    @action(detail=True, methods=['get'])
    def movies(self, request, pk):
        actor = self.get_object()
        movies = actor.movie_set.all()
        serializer = MovieSafeSerializer(movies, many=True)
        return Response(serializer.data)



class MovieModelViewSet(ModelViewSet):
    queryset = Movie.objects.all()

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return MovieSafeSerializer
        elif self.action in ['actors', 'add_actor']:
            return ActorSerializer
        return MovieSerializer

    @action(detail=True, methods=['get'])
    def actors(self, request, pk):
        movie = self.get_object()
        actors = movie.actors.all()
        serializer = ActorSerializer(actors, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='add-actor')
    def add_actor(self, request, pk):
        movie = self.get_object()
        serializer = ActorSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            actor = serializer.instance
            movie.actors.add(actor)
            response = {
                "message": "Actor added successfully",
                "data": serializer.data
            }
            return Response(response, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ActorsAPIView(APIView):
    def get(self, request):
        actors = Actor.objects.all()

        search = request.query_params.get('search')
        if search is not None:
            actors = actors.filter(name__icontains=search)

        ordering = request.query_params.get('order')
        if ordering is not None:
            actors = actors.order_by(ordering)

        year = request.query_params.get('year')
        if year is not None:
            actors = actors.filter(birth_year__gte=year)

        serializer = ActorSerializer(actors, many=True)
        return Response(serializer.data)