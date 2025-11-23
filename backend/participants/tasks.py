"""
Celery tasks for participant management and group drawing.
"""
import random
from celery import shared_task
from django.db import transaction
from championships.models import Championship, ChampionshipStatus
from .models import Player, SelectedTeam, ChampionshipGroup


@shared_task
def draw_groups(championship_id):
    """
    Execute the group draw algorithm with balanced seeding.
    RF-PART-006
    
    Algorithm:
    1. Classify players into Pots based on rank_level
    2. Determine number of groups
    3. Randomly distribute players from each pot to groups
    """
    try:
        championship = Championship.objects.get(id=championship_id)
        
        # Pre-check: championship must be in REGISTRATION status
        if championship.status != ChampionshipStatus.REGISTRATION:
            raise ValueError(f"Championship {championship_id} is not in REGISTRATION status")
        
        # Pre-check: number of participants must match max_participants
        selected_teams_count = SelectedTeam.objects.filter(championship=championship).count()
        if selected_teams_count != championship.max_participants:
            raise ValueError(
                f"Number of participants ({selected_teams_count}) does not match "
                f"max_participants ({championship.max_participants})"
            )
        
        # Only for GROUPS_AND_KNOCKOUT format
        from championships.models import FormatType
        if championship.format != FormatType.GROUPS_AND_KNOCKOUT:
            raise ValueError("Group draw is only available for GROUPS_AND_KNOCKOUT format")
        
        # Get all players for this championship
        players = Player.objects.filter(
            selected_teams__championship=championship
        ).distinct().select_related()
        
        # Classify players into Pots based on rank_level
        pots = {}
        for player in players:
            rank = player.rank_level
            if rank not in pots:
                pots[rank] = []
            pots[rank].append(player)
        
        # Sort pots by rank_level (descending: 5 is highest, 1 is lowest)
        sorted_pot_keys = sorted(pots.keys(), reverse=True)
        
        # Determine number of groups
        # Assuming 4 players per group (can be made configurable)
        players_per_group = 4
        num_groups = (championship.max_participants + players_per_group - 1) // players_per_group
        
        # Generate group names (A, B, C, ...)
        group_names = [chr(65 + i) for i in range(num_groups)]  # A, B, C, ...
        
        # Initialize groups
        groups = {name: [] for name in group_names}
        
        with transaction.atomic():
            # Distribute players from each pot to groups
            for pot_key in sorted_pot_keys:
                pot_players = pots[pot_key].copy()
                random.shuffle(pot_players)  # Randomize within pot
                
                # Distribute players round-robin style
                for i, player in enumerate(pot_players):
                    group_name = group_names[i % num_groups]
                    groups[group_name].append((player, pot_key))
            
            # Clear existing groups for this championship
            ChampionshipGroup.objects.filter(championship=championship).delete()
            
            # Create group assignments
            for group_name, player_list in groups.items():
                for player, seed_level in player_list:
                    ChampionshipGroup.objects.create(
                        championship=championship,
                        group_name=group_name,
                        player=player,
                        seed_level=seed_level
                    )
            
            # Update championship status to IN_PROGRESS
            championship.status = ChampionshipStatus.IN_PROGRESS
            championship.save()
        
        # Trigger match generation (RF-GAME-001)
        from games.tasks import generate_group_matches
        generate_group_matches.delay(str(championship_id))
        
        return f"Successfully drew groups for championship {championship_id}. Created {num_groups} groups."
        
    except Championship.DoesNotExist:
        raise ValueError(f"Championship {championship_id} not found")
    except Exception as e:
        raise Exception(f"Error drawing groups: {str(e)}")

