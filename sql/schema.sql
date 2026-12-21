--
-- PostgreSQL database dump
--

\restrict O4Zx5QTyn8vjVhOguEhiL7D4D6ZXmwjjYUYxhfYl28pmOT69J4oFanE00XqV60X

-- Dumped from database version 18.4 (Debian 18.4-1.pgdg13+1)
-- Dumped by pg_dump version 18.4 (Debian 18.4-1.pgdg13+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: gameweeks; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.gameweeks (
    gameweek_id integer NOT NULL,
    name text NOT NULL,
    deadline_time timestamp with time zone NOT NULL,
    release_time timestamp with time zone,
    average_entry_score integer,
    finished boolean,
    data_checked boolean,
    highest_scoring_entry integer,
    highest_score integer,
    is_previous boolean,
    is_current boolean,
    is_next boolean,
    released boolean,
    ranked_count integer,
    most_selected integer,
    most_transferred_in integer,
    top_element integer,
    transfers_made integer,
    most_captained integer,
    most_vice_captained integer
);


--
-- Name: player_gameweek_stats; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.player_gameweek_stats (
    player_id integer NOT NULL,
    gameweek_id integer NOT NULL,
    minutes integer,
    goals_scored integer,
    assists integer,
    clean_sheets integer,
    goals_conceded integer,
    own_goals integer,
    penalties_saved integer,
    penalties_missed integer,
    yellow_cards integer,
    red_cards integer,
    saves integer,
    bonus integer,
    bps integer,
    influence double precision,
    creativity double precision,
    threat double precision,
    ict_index double precision,
    clearances_blocks_interceptions integer,
    recoveries integer,
    tackles integer,
    defensive_contribution integer,
    starts integer,
    expected_goals double precision,
    expected_assists double precision,
    expected_goal_involvements double precision,
    expected_goals_conceded double precision,
    total_points integer,
    in_dreamteam boolean,
    played boolean
);


--
-- Name: player_snapshots; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.player_snapshots (
    player_id integer NOT NULL,
    gameweek_id integer NOT NULL,
    snapshot_timestamp timestamp with time zone NOT NULL,
    chance_of_playing_next_round double precision,
    chance_of_playing_this_round double precision,
    status text,
    form double precision,
    expected_points_next_gameweek double precision,
    expected_points_current_gameweek double precision,
    now_cost integer,
    selected_by_percent double precision,
    transfers_in_event integer,
    transfers_out_event integer,
    total_points integer,
    points_per_game double precision,
    value_form double precision,
    value_season double precision
);


--
-- Name: players; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.players (
    player_id integer NOT NULL,
    first_name text,
    second_name text,
    web_name text,
    known_name text,
    code integer,
    opta_code text,
    birth_date date,
    team_join_date date,
    player_position integer,
    region integer,
    team_id integer
);


--
-- Name: team_snapshots; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.team_snapshots (
    team_id integer NOT NULL,
    gameweek_id integer NOT NULL,
    snapshot_timestamp timestamp with time zone NOT NULL,
    form double precision,
    played integer,
    points integer,
    "position" integer,
    win integer,
    draw integer,
    loss integer,
    strength integer,
    unavailable boolean,
    strength_overall_home integer,
    strength_overall_away integer,
    strength_attack_home integer,
    strength_attack_away integer,
    strength_defence_home integer,
    strength_defence_away integer
);


--
-- Name: teams; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.teams (
    team_id integer NOT NULL,
    code integer NOT NULL,
    name text NOT NULL,
    short_name text NOT NULL,
    team_division text,
    link_url text,
    pulse_id integer NOT NULL
);


--
-- Name: gameweeks gameweeks_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.gameweeks
    ADD CONSTRAINT gameweeks_pkey PRIMARY KEY (gameweek_id);


--
-- Name: player_gameweek_stats player_gameweek_stats_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.player_gameweek_stats
    ADD CONSTRAINT player_gameweek_stats_pkey PRIMARY KEY (player_id, gameweek_id);


--
-- Name: player_snapshots player_snapshots_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.player_snapshots
    ADD CONSTRAINT player_snapshots_pkey PRIMARY KEY (player_id, gameweek_id, snapshot_timestamp);


--
-- Name: players players_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.players
    ADD CONSTRAINT players_pkey PRIMARY KEY (player_id);


--
-- Name: team_snapshots team_snapshots_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.team_snapshots
    ADD CONSTRAINT team_snapshots_pkey PRIMARY KEY (team_id, gameweek_id, snapshot_timestamp);


--
-- Name: teams teams_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.teams
    ADD CONSTRAINT teams_pkey PRIMARY KEY (team_id);


--
-- Name: player_gameweek_stats fk_player_gameweek_stats_gameweek; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.player_gameweek_stats
    ADD CONSTRAINT fk_player_gameweek_stats_gameweek FOREIGN KEY (gameweek_id) REFERENCES public.gameweeks(gameweek_id);


--
-- Name: player_gameweek_stats fk_player_gameweek_stats_player; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.player_gameweek_stats
    ADD CONSTRAINT fk_player_gameweek_stats_player FOREIGN KEY (player_id) REFERENCES public.players(player_id);


--
-- Name: player_snapshots fk_player_snapshots_gameweek; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.player_snapshots
    ADD CONSTRAINT fk_player_snapshots_gameweek FOREIGN KEY (gameweek_id) REFERENCES public.gameweeks(gameweek_id);


--
-- Name: player_snapshots fk_player_snapshots_player; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.player_snapshots
    ADD CONSTRAINT fk_player_snapshots_player FOREIGN KEY (player_id) REFERENCES public.players(player_id);


--
-- Name: players fk_players_team; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.players
    ADD CONSTRAINT fk_players_team FOREIGN KEY (team_id) REFERENCES public.teams(team_id);


--
-- Name: team_snapshots fk_team_snapshots_gameweek; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.team_snapshots
    ADD CONSTRAINT fk_team_snapshots_gameweek FOREIGN KEY (gameweek_id) REFERENCES public.gameweeks(gameweek_id);


--
-- Name: team_snapshots fk_team_snapshots_team; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.team_snapshots
    ADD CONSTRAINT fk_team_snapshots_team FOREIGN KEY (team_id) REFERENCES public.teams(team_id);


--
-- PostgreSQL database dump complete
--

\unrestrict O4Zx5QTyn8vjVhOguEhiL7D4D6ZXmwjjYUYxhfYl28pmOT69J4oFanE00XqV60X

