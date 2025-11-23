"""
Celery tasks for game management.
"""
from celery import shared_task
from django.db import transaction


@shared_task
def generate_group_matches(championship_id):
    """
    Generate all matches for the GROUP_STAGE after draw is complete.
    RF-GAME-001
    """
    from championships.models import Championship
    from participants.models import ChampionshipGroup
    from .models import Match, MatchStage, MatchStatus
    
    try:
        championship = Championship.objects.get(id=championship_id)
        
        if championship.status != Championship.ChampionshipStatus.IN_PROGRESS:
            raise ValueError(f"Championship {championship_id} is not in IN_PROGRESS status")
        
        # Get all groups for this championship
        groups = ChampionshipGroup.objects.filter(championship=championship).values_list('group_name', flat=True).distinct()
        
        matches_created = 0
        
        with transaction.atomic():
            for group_name in groups:
                # Get all players in this group
                players = ChampionshipGroup.objects.filter(
                    championship=championship,
                    group_name=group_name
                ).select_related('player').values_list('player_id', flat=True)
                
                players_list = list(players)
                
                # Generate matches: every player plays against every other player once
                round_number = 1
                for i, player_home_id in enumerate(players_list):
                    for player_away_id in players_list[i+1:]:
                        Match.objects.create(
                            championship=championship,
                            group_name=group_name,
                            player_home_id=player_home_id,
                            player_away_id=player_away_id,
                            round_number=round_number,
                            stage=MatchStage.GROUP_STAGE,
                            status=MatchStatus.SCHEDULED
                        )
                        matches_created += 1
                        round_number += 1
        
        return f"Created {matches_created} matches for championship {championship_id}"
        
    except Championship.DoesNotExist:
        raise ValueError(f"Championship {championship_id} not found")
    except Exception as e:
        raise Exception(f"Error generating matches: {str(e)}")


@shared_task
def calculate_group_standings(championship_id, group_name=None):
    """
    Calculate and update group standings after a match result.
    RF-GAME-003
    """
    from championships.models import Championship
    from participants.models import ChampionshipGroup
    from .models import Match, MatchResult, MatchStage, GroupStanding
    
    try:
        championship = Championship.objects.get(id=championship_id)
        
        # Determine which groups to recalculate
        if group_name:
            groups_to_process = [group_name]
        else:
            groups_to_process = ChampionshipGroup.objects.filter(
                championship=championship
            ).values_list('group_name', flat=True).distinct()
        
        with transaction.atomic():
            for group in groups_to_process:
                # Get all players in this group
                players_in_group = ChampionshipGroup.objects.filter(
                    championship=championship,
                    group_name=group
                ).values_list('player_id', flat=True)
                
                # Reset standings for all players in this group
                GroupStanding.objects.filter(
                    championship=championship,
                    group_name=group
                ).delete()
                
                # Initialize standings for each player
                for player_id in players_in_group:
                    GroupStanding.objects.create(
                        championship=championship,
                        group_name=group,
                        player_id=player_id,
                        played=0,
                        wins=0,
                        draws=0,
                        losses=0,
                        goals_for=0,
                        goals_against=0,
                        goal_difference=0,
                        points=0
                    )
                
                # Get all completed matches for this group
                completed_matches = Match.objects.filter(
                    championship=championship,
                    group_name=group,
                    stage=MatchStage.GROUP_STAGE,
                    status=MatchStatus.COMPLETED
                ).select_related('result')
                
                # Calculate standings
                for match in completed_matches:
                    if not hasattr(match, 'result'):
                        continue
                    
                    result = match.result
                    home_standing = GroupStanding.objects.get(
                        championship=championship,
                        group_name=group,
                        player=match.player_home
                    )
                    away_standing = GroupStanding.objects.get(
                        championship=championship,
                        group_name=group,
                        player=match.player_away
                    )
                    
                    # Update home player stats
                    home_standing.played += 1
                    home_standing.goals_for += result.score_home
                    home_standing.goals_against += result.score_away
                    
                    # Update away player stats
                    away_standing.played += 1
                    away_standing.goals_for += result.score_away
                    away_standing.goals_against += result.score_home
                    
                    # Determine winner
                    if result.score_home > result.score_away:
                        home_standing.wins += 1
                        home_standing.points += 3
                        away_standing.losses += 1
                    elif result.score_away > result.score_home:
                        away_standing.wins += 1
                        away_standing.points += 3
                        home_standing.losses += 1
                    else:
                        home_standing.draws += 1
                        home_standing.points += 1
                        away_standing.draws += 1
                        away_standing.points += 1
                    
                    # Update goal difference
                    home_standing.goal_difference = home_standing.goals_for - home_standing.goals_against
                    away_standing.goal_difference = away_standing.goals_for - away_standing.goals_against
                    
                    home_standing.save()
                    away_standing.save()
        
        return f"Updated standings for championship {championship_id}"
        
    except Championship.DoesNotExist:
        raise ValueError(f"Championship {championship_id} not found")
    except Exception as e:
        raise Exception(f"Error calculating standings: {str(e)}")

