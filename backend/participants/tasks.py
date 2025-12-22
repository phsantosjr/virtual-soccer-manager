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
        
        # Pre-check: championship must be in DRAFT or REGISTRATION status
        # (DRAFT is allowed and will be transitioned to REGISTRATION)
        if championship.status not in [ChampionshipStatus.DRAFT, ChampionshipStatus.REGISTRATION]:
            raise ValueError(
                f"Championship {championship_id} is not in DRAFT or REGISTRATION status. "
                f"Current status: {championship.status}"
            )
        
        # If in DRAFT, transition to REGISTRATION
        if championship.status == ChampionshipStatus.DRAFT:
            championship.status = ChampionshipStatus.REGISTRATION
            championship.save()
        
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
        
        # Determine number of groups and players per group
        # Target: 4 players per group (can be made configurable)
        players_per_group = 4
        total_players = championship.max_participants
        
        # Calculate ideal number of groups
        # If total_players is divisible by players_per_group, use exact division
        # Otherwise, distribute as evenly as possible
        if total_players % players_per_group == 0:
            # Perfect division: all groups have exactly players_per_group
            num_groups = total_players // players_per_group
            group_sizes = [players_per_group] * num_groups
        else:
            # Not perfectly divisible: distribute as evenly as possible
            num_groups = (total_players + players_per_group - 1) // players_per_group
            # Calculate base size and remainder
            base_size = total_players // num_groups
            remainder = total_players % num_groups
            # First 'remainder' groups get base_size + 1, rest get base_size
            group_sizes = [base_size + 1] * remainder + [base_size] * (num_groups - remainder)
        
        # Generate group names (A, B, C, ...)
        group_names = [chr(65 + i) for i in range(num_groups)]  # A, B, C, ...
        
        # Initialize groups with target sizes
        groups = {name: [] for name in group_names}
        group_target_sizes = {name: size for name, size in zip(group_names, group_sizes)}
        
        with transaction.atomic():
            # Distribute players from each pot to groups
            # Use a balanced distribution algorithm that respects target group sizes
            # Track how many players each group has received so far
            group_current_sizes = {name: 0 for name in group_names}
            
            for pot_key in sorted_pot_keys:
                pot_players = pots[pot_key].copy()
                random.shuffle(pot_players)  # Randomize within pot
                
                # Calculate how many players from this pot each group should get
                pot_size = len(pot_players)
                players_per_group_from_pot = pot_size // num_groups
                remainder_players = pot_size % num_groups
                
                # Create a list of groups sorted by how many players they still need
                # Groups that need more players get priority
                groups_by_need = sorted(
                    group_names,
                    key=lambda name: group_target_sizes[name] - group_current_sizes[name],
                    reverse=True
                )
                
                # Distribute players to groups, prioritizing groups that need more players
                player_index = 0
                for group_idx, group_name in enumerate(groups_by_need):
                    # Calculate how many players this group should get from this pot
                    num_players_for_this_group = players_per_group_from_pot
                    if group_idx < remainder_players:
                        num_players_for_this_group += 1
                    
                    # Check how many players this group still needs
                    players_needed = group_target_sizes[group_name] - group_current_sizes[group_name]
                    
                    # Don't assign more players than the group needs
                    num_players_to_assign = min(num_players_for_this_group, players_needed)
                    
                    # Add players to this group
                    for _ in range(num_players_to_assign):
                        if player_index < len(pot_players):
                            groups[group_name].append((pot_players[player_index], pot_key))
                            group_current_sizes[group_name] += 1
                            player_index += 1
                
                # If there are remaining players from this pot, distribute them to groups that still need players
                if player_index < len(pot_players):
                    remaining_players = pot_players[player_index:]
                    for player in remaining_players:
                        # Find a group that still needs players (sorted by need)
                        assigned = False
                        for group_name in sorted(
                            group_names,
                            key=lambda name: group_target_sizes[name] - group_current_sizes[name],
                            reverse=True
                        ):
                            if group_current_sizes[group_name] < group_target_sizes[group_name]:
                                groups[group_name].append((player, pot_key))
                                group_current_sizes[group_name] += 1
                                assigned = True
                                break
                        
                        if not assigned:
                            # This shouldn't happen if the algorithm is correct
                            raise ValueError(
                                f"Cannot assign player {player} from pot {pot_key}: "
                                f"all groups are full. Current sizes: {group_current_sizes}, "
                                f"Target sizes: {group_target_sizes}"
                            )
            
            # Validate group sizes match targets
            for group_name in group_names:
                actual_size = len(groups[group_name])
                target_size = group_target_sizes[group_name]
                if actual_size != target_size:
                    raise ValueError(
                        f"Group {group_name} has {actual_size} players but target is {target_size}. "
                        f"Distribution algorithm error."
                    )
            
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

