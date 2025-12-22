"""
Celery tasks for game management.
"""
from celery import shared_task
from django.db import transaction
from django.db.models import Q


@shared_task
def generate_group_matches(championship_id):
    """
    Generate all matches for the GROUP_STAGE after draw is complete.
    RF-GAME-001
    
    This function will delete any existing GROUP_STAGE matches for the championship
    before creating new ones to avoid duplicates.
    """
    from championships.models import Championship, ChampionshipStatus
    from participants.models import ChampionshipGroup
    from .models import Match, MatchStage, MatchStatus
    
    try:
        championship = Championship.objects.get(id=championship_id)
        
        if championship.status != ChampionshipStatus.IN_PROGRESS:
            raise ValueError(f"Championship {championship_id} is not in IN_PROGRESS status")
        
        # Get all groups for this championship
        groups = ChampionshipGroup.objects.filter(championship=championship).values_list('group_name', flat=True).distinct()
        
        matches_created = 0
        
        with transaction.atomic():
            # Delete all existing GROUP_STAGE matches for this championship to avoid duplicates
            # This ensures that if the task is run multiple times, we don't create duplicate matches
            existing_matches = Match.objects.filter(
                championship=championship,
                stage=MatchStage.GROUP_STAGE
            )
            existing_matches_count = existing_matches.count()
            
            if existing_matches_count > 0:
                existing_matches.delete()
            
            # Generate matches for each group
            for group_name in groups:
                # Get all players in this group
                players = ChampionshipGroup.objects.filter(
                    championship=championship,
                    group_name=group_name
                ).select_related('player').values_list('player_id', flat=True)
                
                players_list = list(players)
                
                if len(players_list) < 2:
                    # Skip groups with less than 2 players
                    continue
                
                # Round-robin tournament algorithm
                # Ensures each team plays exactly once per round
                num_players = len(players_list)
                
                # If odd number of players, we'll handle it by having one team rest per round
                # Number of rounds: N-1 if N is even, N if N is odd
                num_rounds = num_players - 1 if num_players % 2 == 0 else num_players
                
                # Create a working list (if odd, we'll add None as a "bye")
                working_list = players_list.copy()
                if num_players % 2 == 1:
                    working_list.append(None)  # None represents a bye
                    num_players += 1
                
                # Generate rounds using round-robin algorithm
                rounds = []
                for round_idx in range(num_rounds):
                    round_matches = []
                    
                    # Pair teams: first with last, second with second-to-last, etc.
                    for i in range(num_players // 2):
                        player1 = working_list[i]
                        player2 = working_list[num_players - 1 - i]
                        
                        # Skip if either is None (bye) or if it's the same player
                        if player1 is None or player2 is None:
                            continue
                        
                        # Add match (first player is home, second is away)
                        round_matches.append((player1, player2))
                    
                    rounds.append(round_matches)
                    
                    # Rotate players for next round (except first player stays fixed)
                    # Move last player to second position, shift others right
                    if round_idx < num_rounds - 1:  # Don't rotate after last round
                        working_list = [working_list[0]] + [working_list[-1]] + working_list[1:-1]
                
                # Create matches from rounds
                for round_number, round_matches in enumerate(rounds, start=1):
                    for player_home_id, player_away_id in round_matches:
                        # Check if this match already exists (safety check)
                        existing_match = Match.objects.filter(
                            championship=championship,
                            group_name=group_name,
                            player_home_id=player_home_id,
                            player_away_id=player_away_id,
                            stage=MatchStage.GROUP_STAGE
                        ).first()
                        
                        if not existing_match:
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
        
        return f"Created {matches_created} matches for championship {championship_id} (deleted {existing_matches_count} existing matches)"
        
    except Championship.DoesNotExist:
        raise ValueError(f"Championship {championship_id} not found")
    except Exception as e:
        raise Exception(f"Error generating matches: {str(e)}")


@shared_task
def generate_knockout_bracket(championship_id):
    """
    Generate knockout bracket matches after group stage is complete.
    RF-GAME-005
    
    Implements the Cross-Over algorithm as described in 07_KNOCKOUT_LOGIC.md:
    1. Get top 2 teams from each group (always 2 per group)
    2. Pair groups adjacently (A with B, C with D, etc.)
    3. Create matches: 1st of Group X vs 2nd of Group X+1, and 1st of Group X+1 vs 2nd of Group X
    4. Ensure 1st and 2nd of same group are on opposite sides of bracket
    5. Determine stages based on total qualified teams
    """
    import logging
    logger = logging.getLogger(__name__)
    
    from championships.models import Championship
    from participants.models import ChampionshipGroup
    from .models import Match, MatchStage, MatchStatus, GroupStanding
    
    try:
        championship = Championship.objects.get(id=championship_id)
    except Championship.DoesNotExist:
        raise ValueError(f"Championship {championship_id} not found")
    
    with transaction.atomic():
        # Delete any existing knockout matches before creating new ones
        # This ensures idempotency and prevents duplicates
        # Use select_for_update to lock the championship during this operation
        championship = Championship.objects.select_for_update().get(id=championship_id)
        
        existing_knockout_matches = Match.objects.filter(
            championship=championship
        ).exclude(stage=MatchStage.GROUP_STAGE)
        
        if existing_knockout_matches.exists():
            existing_count = existing_knockout_matches.count()
            existing_knockout_matches.delete()
            logger.info(f'Deleted {existing_count} existing knockout matches for championship {championship_id}')
        
        # Get all groups, sorted alphabetically (A, B, C, ...)
        # Use distinct() properly - when using values_list with flat=True, distinct() should work
        # But to be extra safe, convert to set then back to list
        groups = sorted(set(ChampionshipGroup.objects.filter(
            championship=championship
        ).values_list('group_name', flat=True).distinct()))
        
        logger.info(f'Found {len(groups)} unique groups: {groups}')
        
        if len(groups) < 2:
            raise ValueError(f"Not enough groups ({len(groups)}). Need at least 2 groups for knockout.")
        
        # Get top 2 teams from each group
        # Structure: {group_name: [1st_place_player, 2nd_place_player]}
        group_qualifiers = {}
        
        logger.info(f'Processing {len(groups)} groups: {groups}')
        
        for group_name in groups:
            # Get standings for this group, ordered by points, goal difference, goals for, wins
            standings = GroupStanding.objects.filter(
                championship=championship,
                group_name=group_name
            ).order_by('-points', '-goal_difference', '-goals_for', '-wins')[:2]
            
            logger.info(f'Group {group_name}: Found {len(standings)} standings')
            
            if len(standings) < 2:
                logger.warning(f"Group {group_name} does not have enough teams with standings ({len(standings)}). Need at least 2. Skipping this group.")
                continue  # Skip this group instead of raising error
            
            first_player = standings[0].player
            second_player = standings[1].player
            
            # Validate: Ensure 1st and 2nd are different players
            if first_player.id == second_player.id:
                raise ValueError(f"Group {group_name}: 1st and 2nd place are the same player (ID: {first_player.id})")
            
            # Verify players actually belong to this group
            first_player_group = ChampionshipGroup.objects.filter(
                championship=championship,
                player=first_player
            ).values_list('group_name', flat=True).first()
            second_player_group = ChampionshipGroup.objects.filter(
                championship=championship,
                player=second_player
            ).values_list('group_name', flat=True).first()
            
            if first_player_group != group_name:
                logger.error(f"Data integrity issue: Player {first_player.id} (1st place of Group {group_name}) actually belongs to Group {first_player_group}")
                raise ValueError(f"Data integrity error: Player {first_player.id} (1st place of Group {group_name}) actually belongs to Group {first_player_group}")
            
            if second_player_group != group_name:
                logger.error(f"Data integrity issue: Player {second_player.id} (2nd place of Group {group_name}) actually belongs to Group {second_player_group}")
                raise ValueError(f"Data integrity error: Player {second_player.id} (2nd place of Group {group_name}) actually belongs to Group {second_player_group}")
            
            group_qualifiers[group_name] = [
                first_player,   # 1st place
                second_player   # 2nd place
            ]
            
            logger.info(f'Group {group_name} qualifiers: 1st={first_player.id} ({first_player.team_name}, Group: {first_player_group}), 2nd={second_player.id} ({second_player.team_name}, Group: {second_player_group})')
        
        # Log summary of all qualifiers
        logger.info(f'Total groups with qualifiers: {len(group_qualifiers)}')
        for group_name, qualifiers in group_qualifiers.items():
            logger.info(f'  Group {group_name}: 1st={qualifiers[0].id}, 2nd={qualifiers[1].id}')
        
        # CRITICAL: Ensure we have at least 2 groups before proceeding
        if len(group_qualifiers) < 2:
            raise ValueError(
                f"Not enough groups with qualifiers ({len(group_qualifiers)}). "
                f"Need at least 2 groups for knockout bracket. "
                f"Groups found: {list(group_qualifiers.keys())}"
            )
        
        # Validate: Check for duplicate players (shouldn't happen, but safety check)
        all_players = []
        for group_name, qualifiers in group_qualifiers.items():
            all_players.extend(qualifiers)
            # Validate within group
            if qualifiers[0].id == qualifiers[1].id:
                raise ValueError(f"Group {group_name}: 1st and 2nd place are the same player (ID: {qualifiers[0].id})")
        
        # Check for duplicates across groups
        player_ids = [p.id for p in all_players]
        if len(player_ids) != len(set(player_ids)):
            duplicates = [pid for pid in player_ids if player_ids.count(pid) > 1]
            raise ValueError(f"Duplicate players found in group qualifiers: {duplicates}. A player cannot be in multiple groups.")
        
        # Determine number of qualified teams and stages needed
        num_qualified = len(all_players)
        
        # Determine stages based on total qualified teams (always power of 2)
        # 8 teams -> 4 matches -> Semi Finals
        # 16 teams -> 8 matches -> Quarter Finals
        # 32 teams -> 16 matches -> Round of 16
        if num_qualified == 4:
            first_stage = MatchStage.SEMI_FINALS
            stages = [MatchStage.SEMI_FINALS, MatchStage.FINAL]
        elif num_qualified == 8:
            first_stage = MatchStage.QUARTER_FINALS
            stages = [MatchStage.QUARTER_FINALS, MatchStage.SEMI_FINALS, MatchStage.FINAL]
        elif num_qualified == 16:
            first_stage = MatchStage.ROUND_OF_16
            stages = [MatchStage.ROUND_OF_16, MatchStage.QUARTER_FINALS, MatchStage.SEMI_FINALS, MatchStage.FINAL]
        elif num_qualified == 32:
            first_stage = MatchStage.ROUND_OF_16  # Will need to add more stages if supporting 32
            stages = [MatchStage.ROUND_OF_16, MatchStage.QUARTER_FINALS, MatchStage.SEMI_FINALS, MatchStage.FINAL]
        else:
            raise ValueError(f"Unsupported number of qualified teams: {num_qualified}. Expected 4, 8, 16, or 32.")
        
        # Implement Cross-Over algorithm
        # Pair groups: A with B, C with D, E with F, etc.
        matches_created = 0
        upper_bracket = []  # Will contain matches for upper side of bracket
        lower_bracket = []  # Will contain matches for lower side of bracket
        
        logger.info(f'Starting match creation for {len(groups)} groups: {groups}')
        
        for i in range(0, len(groups), 2):
            if i + 1 >= len(groups):
                # Odd number of groups - last group gets special handling
                # For now, we'll skip if odd (shouldn't happen with proper setup)
                logger.warning(f'Odd number of groups ({len(groups)}). Skipping last group {groups[i]}')
                continue
            
            logger.info(f'Processing pair {i//2 + 1}: Groups {groups[i]} and {groups[i+1]}')
            
            group_x = groups[i]      # Group X (e.g., A, C, E)
            group_x_plus = groups[i + 1]  # Group X+1 (e.g., B, D, F)
            
            # CRITICAL: Ensure we have qualifiers for both groups
            if group_x not in group_qualifiers:
                raise ValueError(f"Group {group_x} not found in qualifiers. Available groups: {list(group_qualifiers.keys())}")
            if group_x_plus not in group_qualifiers:
                raise ValueError(f"Group {group_x_plus} not found in qualifiers. Available groups: {list(group_qualifiers.keys())}")
            
            # CRITICAL: Ensure groups are different
            if group_x == group_x_plus:
                raise ValueError(
                    f"Cannot pair groups: Group {group_x} is being paired with itself. "
                    f"This should never happen. Check group list: {groups}"
                )
            
            # Get qualifiers
            x_first = group_qualifiers[group_x][0]      # 1st of Group X
            x_second = group_qualifiers[group_x][1]     # 2nd of Group X
            x_plus_first = group_qualifiers[group_x_plus][0]   # 1st of Group X+1
            x_plus_second = group_qualifiers[group_x_plus][1]  # 2nd of Group X+1
            
            logger.info(f'  Group {group_x}: 1st={x_first.id}, 2nd={x_second.id}')
            logger.info(f'  Group {group_x_plus}: 1st={x_plus_first.id}, 2nd={x_plus_second.id}')
            
            # Validate: Ensure no self-match within groups
            if x_first.id == x_second.id:
                raise ValueError(f"Group {group_x}: 1st and 2nd place are the same player (ID: {x_first.id})")
            if x_plus_first.id == x_plus_second.id:
                raise ValueError(f"Group {group_x_plus}: 1st and 2nd place are the same player (ID: {x_plus_first.id})")
            
            # CRITICAL VALIDATION: Verify players actually belong to their assigned groups
            # Check Group X players
            x_first_group = ChampionshipGroup.objects.filter(
                championship=championship,
                player=x_first
            ).values_list('group_name', flat=True).first()
            x_second_group = ChampionshipGroup.objects.filter(
                championship=championship,
                player=x_second
            ).values_list('group_name', flat=True).first()
            
            # Check Group X+1 players
            x_plus_first_group = ChampionshipGroup.objects.filter(
                championship=championship,
                player=x_plus_first
            ).values_list('group_name', flat=True).first()
            x_plus_second_group = ChampionshipGroup.objects.filter(
                championship=championship,
                player=x_plus_second
            ).values_list('group_name', flat=True).first()
            
            # Validate group assignments
            if x_first_group != group_x:
                raise ValueError(
                    f"Data integrity error: Player {x_first.id} (supposedly 1st of Group {group_x}) "
                    f"actually belongs to Group {x_first_group}"
                )
            if x_second_group != group_x:
                raise ValueError(
                    f"Data integrity error: Player {x_second.id} (supposedly 2nd of Group {group_x}) "
                    f"actually belongs to Group {x_second_group}"
                )
            if x_plus_first_group != group_x_plus:
                raise ValueError(
                    f"Data integrity error: Player {x_plus_first.id} (supposedly 1st of Group {group_x_plus}) "
                    f"actually belongs to Group {x_plus_first_group}"
                )
            if x_plus_second_group != group_x_plus:
                raise ValueError(
                    f"Data integrity error: Player {x_plus_second.id} (supposedly 2nd of Group {group_x_plus}) "
                    f"actually belongs to Group {x_plus_second_group}"
                )
            
            # Validate: Ensure we're not matching players from the same group
            # Match 1 should be: X1 vs X+1_2 (different groups)
            # Match 2 should be: X+1_1 vs X2 (different groups)
            if x_first.id == x_plus_second.id or x_second.id == x_plus_first.id:
                raise ValueError(
                    f"Invalid cross-over: Groups {group_x} and {group_x_plus} have overlapping players. "
                    f"Group {group_x}: 1st={x_first.id}, 2nd={x_second.id}. "
                    f"Group {group_x_plus}: 1st={x_plus_first.id}, 2nd={x_plus_second.id}"
                )
            
            logger.info(f'Creating matches for groups {group_x} and {group_x_plus}:')
            logger.info(f'  Match 1 (Upper): {group_x}1 (ID: {x_first.id}, Group: {x_first_group}) vs {group_x_plus}2 (ID: {x_plus_second.id}, Group: {x_plus_second_group})')
            logger.info(f'  Match 2 (Lower): {group_x_plus}1 (ID: {x_plus_first.id}, Group: {x_plus_first_group}) vs {group_x}2 (ID: {x_second.id}, Group: {x_second_group})')
            
            # Final validation before creating matches: Ensure players are from different groups
            # This should never happen if the algorithm is correct, but let's be extra safe
            if x_first.id == x_plus_second.id:
                raise ValueError(
                    f"CRITICAL: Invalid match creation attempt - Group {group_x} 1st place (ID: {x_first.id}) "
                    f"is the same as Group {group_x_plus} 2nd place. This indicates a data integrity issue."
                )
            if x_second.id == x_plus_first.id:
                raise ValueError(
                    f"CRITICAL: Invalid match creation attempt - Group {group_x} 2nd place (ID: {x_second.id}) "
                    f"is the same as Group {group_x_plus} 1st place. This indicates a data integrity issue."
                )
            
            # Match 1: 1st of Group X vs 2nd of Group X+1 (Upper bracket)
            # Check for duplicates using both player combinations (home/away can be swapped)
            existing_match1 = Match.objects.filter(
                championship=championship,
                stage=first_stage,
                round_number=1
            ).filter(
                (Q(player_home_id=x_first.id) & Q(player_away_id=x_plus_second.id)) |
                (Q(player_home_id=x_plus_second.id) & Q(player_away_id=x_first.id))
            ).first()
            
            if existing_match1:
                logger.warning(f'Match 1 already exists: {existing_match1.id} for {group_x}1 vs {group_x_plus}2')
                upper_bracket.append(existing_match1)
            else:
                # Double-check: Ensure we're not creating a match between players from the same group
                # This should never happen due to validation above, but extra safety
                if x_first.id == x_plus_second.id:
                    raise ValueError(f"Cannot create match: Both players are the same (ID: {x_first.id})")
                
                # CRITICAL VALIDATION: Verify players are from different groups before creating match
                # Get actual group assignments from database
                x_first_actual_group = ChampionshipGroup.objects.filter(
                    championship=championship,
                    player=x_first
                ).values_list('group_name', flat=True).first()
                x_plus_second_actual_group = ChampionshipGroup.objects.filter(
                    championship=championship,
                    player=x_plus_second
                ).values_list('group_name', flat=True).first()
                
                if x_first_actual_group == x_plus_second_actual_group:
                    raise ValueError(
                        f"Cannot create match: Both players are from the same group ({x_first_actual_group}). "
                        f"Player {x_first.id} ({x_first.team_name}) and Player {x_plus_second.id} ({x_plus_second.team_name}) "
                        f"both belong to Group {x_first_actual_group}. This violates the Cross-Over algorithm."
                    )
                
                match1 = Match.objects.create(
                    championship=championship,
                    group_name=None,  # No group for knockout
                    player_home=x_first,
                    player_away=x_plus_second,
                    round_number=1,
                    stage=first_stage,
                    status=MatchStatus.SCHEDULED
                )
                upper_bracket.append(match1)
                matches_created += 1
                logger.info(f'Created match 1: {group_x}1 (ID: {x_first.id}, {x_first.team_name}, Group: {x_first_actual_group}) vs {group_x_plus}2 (ID: {x_plus_second.id}, {x_plus_second.team_name}, Group: {x_plus_second_actual_group})')
            
            # Match 2: 1st of Group X+1 vs 2nd of Group X (Lower bracket)
            existing_match2 = Match.objects.filter(
                championship=championship,
                stage=first_stage,
                round_number=1
            ).filter(
                (Q(player_home_id=x_plus_first.id) & Q(player_away_id=x_second.id)) |
                (Q(player_home_id=x_second.id) & Q(player_away_id=x_plus_first.id))
            ).first()
            
            if existing_match2:
                logger.warning(f'Match 2 already exists: {existing_match2.id} for {group_x_plus}1 vs {group_x}2')
                lower_bracket.append(existing_match2)
            else:
                # Double-check: Ensure we're not creating a match between players from the same group
                if x_plus_first.id == x_second.id:
                    raise ValueError(f"Cannot create match: Both players are the same (ID: {x_plus_first.id})")
                
                # CRITICAL VALIDATION: Verify players are from different groups before creating match
                # Get actual group assignments from database
                x_plus_first_actual_group = ChampionshipGroup.objects.filter(
                    championship=championship,
                    player=x_plus_first
                ).values_list('group_name', flat=True).first()
                x_second_actual_group = ChampionshipGroup.objects.filter(
                    championship=championship,
                    player=x_second
                ).values_list('group_name', flat=True).first()
                
                if x_plus_first_actual_group == x_second_actual_group:
                    raise ValueError(
                        f"Cannot create match: Both players are from the same group ({x_plus_first_actual_group}). "
                        f"Player {x_plus_first.id} ({x_plus_first.team_name}) and Player {x_second.id} ({x_second.team_name}) "
                        f"both belong to Group {x_plus_first_actual_group}. This violates the Cross-Over algorithm."
                    )
                
                match2 = Match.objects.create(
                    championship=championship,
                    group_name=None,  # No group for knockout
                    player_home=x_plus_first,
                    player_away=x_second,
                    round_number=1,
                    stage=first_stage,
                    status=MatchStatus.SCHEDULED
                )
                lower_bracket.append(match2)
                matches_created += 1
                logger.info(f'Created match 2: {group_x_plus}1 (ID: {x_plus_first.id}, {x_plus_first.team_name}, Group: {x_plus_first_actual_group}) vs {group_x}2 (ID: {x_second.id}, {x_second.team_name}, Group: {x_second_actual_group})')
        
        # Validate: Ensure 1st and 2nd of same group are in opposite brackets
        # This is guaranteed by the algorithm above, but let's verify
        # Only validate groups that have matches created (paired groups)
        paired_groups = set()
        for i in range(0, len(groups), 2):
            if i + 1 < len(groups):
                paired_groups.add(groups[i])
                paired_groups.add(groups[i + 1])
        
        # Get all created matches from database to ensure we're checking the actual data
        all_created_matches = Match.objects.filter(
            championship=championship,
            stage=first_stage,
            round_number=1
        ).select_related('player_home', 'player_away')
        
        # Separate into upper and lower brackets based on actual matches
        upper_bracket_db = []
        lower_bracket_db = []
        
        for match in all_created_matches:
            # Determine which bracket this match belongs to based on the algorithm
            # Upper: 1st of Group X vs 2nd of Group X+1
            # Lower: 1st of Group X+1 vs 2nd of Group X
            # We can identify by checking which groups the players came from
            match_in_upper = False
            match_in_lower = False
            
            for i in range(0, len(groups), 2):
                if i + 1 >= len(groups):
                    continue
                    
                group_x = groups[i]
                group_x_plus = groups[i + 1]
                
                x_first_id = group_qualifiers[group_x][0].id
                x_plus_second_id = group_qualifiers[group_x_plus][1].id
                x_plus_first_id = group_qualifiers[group_x_plus][0].id
                x_second_id = group_qualifiers[group_x][1].id
                
                # Check if this match is the upper bracket match (X1 vs X+1_2)
                if (match.player_home_id == x_first_id and match.player_away_id == x_plus_second_id) or \
                   (match.player_home_id == x_plus_second_id and match.player_away_id == x_first_id):
                    match_in_upper = True
                    break
                
                # Check if this match is the lower bracket match (X+1_1 vs X2)
                if (match.player_home_id == x_plus_first_id and match.player_away_id == x_second_id) or \
                   (match.player_home_id == x_second_id and match.player_away_id == x_plus_first_id):
                    match_in_lower = True
                    break
            
            if match_in_upper:
                upper_bracket_db.append(match)
            elif match_in_lower:
                lower_bracket_db.append(match)
        
        # Now validate using the actual database matches
        for group_name in paired_groups:
            if group_name not in group_qualifiers:
                continue
                
            qualifiers = group_qualifiers[group_name]
            first_place_id = qualifiers[0].id
            second_place_id = qualifiers[1].id
            
            # Check in database matches
            first_in_upper = any(m.player_home_id == first_place_id or m.player_away_id == first_place_id for m in upper_bracket_db)
            first_in_lower = any(m.player_home_id == first_place_id or m.player_away_id == first_place_id for m in lower_bracket_db)
            second_in_upper = any(m.player_home_id == second_place_id or m.player_away_id == second_place_id for m in upper_bracket_db)
            second_in_lower = any(m.player_home_id == second_place_id or m.player_away_id == second_place_id for m in lower_bracket_db)
            
            # Check if both players are in matches
            first_in_match = first_in_upper or first_in_lower
            second_in_match = second_in_upper or second_in_lower
            
            if not (first_in_match and second_in_match):
                continue
            
            # 1st and 2nd should be in opposite brackets
            if (first_in_upper and second_in_upper) or (first_in_lower and second_in_lower):
                # Find which matches contain these players
                first_matches = [m.id for m in all_created_matches if m.player_home_id == first_place_id or m.player_away_id == first_place_id]
                second_matches = [m.id for m in all_created_matches if m.player_home_id == second_place_id or m.player_away_id == second_place_id]
                
                # Get match details for debugging
                first_match_details = [
                    f"Match {m.id}: {m.player_home_id} vs {m.player_away_id}" 
                    for m in all_created_matches 
                    if m.player_home_id == first_place_id or m.player_away_id == first_place_id
                ]
                second_match_details = [
                    f"Match {m.id}: {m.player_home_id} vs {m.player_away_id}" 
                    for m in all_created_matches 
                    if m.player_home_id == second_place_id or m.player_away_id == second_place_id
                ]
                
                raise ValueError(
                    f"Group {group_name}: 1st and 2nd place are in the same bracket side. "
                    f"First place (ID: {first_place_id}) in upper: {first_in_upper}, lower: {first_in_lower}. "
                    f"Second place (ID: {second_place_id}) in upper: {second_in_upper}, lower: {second_in_lower}. "
                    f"Total matches created: {len(all_created_matches)}. "
                    f"First matches: {first_match_details}. "
                    f"Second matches: {second_match_details}. "
                    f"This suggests duplicate matches were created. Check if function was called multiple times."
                )
        
        return {
            'qualified_teams': num_qualified,
            'bracket_size': num_qualified,  # Same as qualified_teams for knockout bracket
            'groups_count': len(groups),
            'first_stage': first_stage,
            'stages': [s[0] for s in stages],
            'matches_created': matches_created,
            'upper_bracket_matches': len(upper_bracket),
            'lower_bracket_matches': len(lower_bracket)
        }


@shared_task
def calculate_group_standings(championship_id, group_name=None):
    """
    Calculate and update group standings after a match result.
    RF-GAME-003
    """
    from championships.models import Championship
    from participants.models import ChampionshipGroup
    from .models import Match, MatchStage, MatchStatus, GroupStanding
    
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
                # Delete existing standings first (outside the loop to avoid race conditions)
                GroupStanding.objects.filter(
                    championship=championship,
                    group_name=group
                ).delete()
                
                # Initialize standings for each player
                # Use update_or_create to handle race conditions if delete didn't complete
                for player_id in players_in_group:
                    GroupStanding.objects.update_or_create(
                        championship=championship,
                        group_name=group,
                        player_id=player_id,
                        defaults={
                            'played': 0,
                            'wins': 0,
                            'draws': 0,
                            'losses': 0,
                            'goals_for': 0,
                            'goals_against': 0,
                            'goal_difference': 0,
                            'points': 0
                        }
                    )
                
                # Get all completed matches for this group
                completed_matches = Match.objects.filter(
                    championship=championship,
                    group_name=group,
                    stage=MatchStage.GROUP_STAGE,
                    status=MatchStatus.COMPLETED
                ).exclude(score_home__isnull=True).exclude(score_away__isnull=True)
                
                # Calculate standings
                for match in completed_matches:
                    if match.score_home is None or match.score_away is None:
                        continue
                    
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
                    home_standing.goals_for += match.score_home
                    home_standing.goals_against += match.score_away
                    
                    # Update away player stats
                    away_standing.played += 1
                    away_standing.goals_for += match.score_away
                    away_standing.goals_against += match.score_home
                    
                    # Determine winner
                    if match.score_home > match.score_away:
                        home_standing.wins += 1
                        home_standing.points += 3
                        away_standing.losses += 1
                    elif match.score_away > match.score_home:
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

