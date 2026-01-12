import os
from flask import Flask, render_template, request, session, redirect, url_for, jsonify
from datetime import datetime
import time
import sqlite3
from sqlite3 import OperationalError
import requests as r
from flask_babel import Babel, gettext as _

app = Flask(__name__)
app.secret_key = os.urandom(24)

app.config['BABEL_DEFAULT_LOCALE'] = 'fr'
app.config['BABEL_SUPPORTED_LOCALES'] = ['fr', 'en']


def get_locale():
    if 'language' in session:
        return session['language']
    return request.accept_languages.best_match(app.config['BABEL_SUPPORTED_LOCALES'])


babel = Babel(app, locale_selector=get_locale)


@app.route('/change_language/<language>')
def change_language(language):
    if language in app.config['BABEL_SUPPORTED_LOCALES']:
        session['language'] = language
    return redirect(request.referrer or url_for('hello_world'))


class IngredientAutocomplete:
    def __init__(self):
        self.url = "https://thecocktaildb.com/api/json/v2/1/list.php?i=list"
        self.all_ingredients = []
        self.load_ingredients()

    def load_ingredients(self):
        """Charge la liste des ingrédients depuis l'API"""
        try:
            response = r.get(self.url)
            response.raise_for_status()
            data = response.json()
            self.all_ingredients = [
                drink['strIngredient1'].strip()
                for drink in data['drinks']
            ]
        except Exception as e:
            print(f"Erreur lors du chargement des ingrédients : {e}")

    def get_suggestions(self, text, max_results=10):
        """Retourne les suggestions basées sur le texte saisi"""
        if len(text) < 2:
            return []

        text_lower = text.lower()
        results = [
            ing for ing in self.all_ingredients
            if text_lower in ing.lower()
        ]
        return results[:max_results]


# Instance globale d'autocomplétion
autocomplete = IngredientAutocomplete()


# === ROUTES API ===
@app.route('/api/suggestions')
def suggestions():
    """Endpoint pour l'autocomplétion"""
    text = request.args.get('q', '')
    suggestions = autocomplete.get_suggestions(text)
    return jsonify(suggestions)


def chooseCocktail():
    url = "https://www.thecocktaildb.com/api/json/v1/1/random.php"
    req = r.get(url)
    print(req.json())
    return req.json()["drinks"][0]


def correctIngredient(ingredient, cocktail):
    for i in range(1, 15):
        ing = cocktail.get(f"strIngredient{i}")
        if ing and ing.upper() == ingredient:
            return True
    return False


def get_ingredients(cocktail):
    res = []
    for i in range(1, 15):
        if cocktail["strIngredient" + str(i)] != None:
            res.append(cocktail["strIngredient" + str(i)].upper())
    return res


@app.route('/')
def hello_world():
    init_db()
    return render_template('index.html', _=_)


@app.route('/game')
def game():
    # initialisation cocktail + guesses si pas encore en session
    if 'cocktail_normal' not in session:
        cocktail = chooseCocktail()
        session['cocktail_normal'] = cocktail
        session['guesses_normal'] = []
        ingredients = get_ingredients(cocktail)
        session['missing_ingredients_normal'] = ingredients
        # Stocker l'heure de fin (maintenant + 60 secondes)
        session['end_time_normal'] = time.time() + 60
        # Gestion des scores
        session['nb_trouves_normal'] = 0
        session['nb_total_normal'] = len(ingredients)

    # calculer le temps restant basé sur end_time
    end_time = session.get('end_time_normal', time.time() + 60)
    remaining_seconds = end_time - time.time()

    if remaining_seconds <= 0:
        session['remaining_seconds_normal'] = 0
        return redirect(url_for('scoreboard'))

    session['remaining_seconds_normal'] = round(remaining_seconds, 2)

    cocktail = session['cocktail_normal']
    guesses = session.get('guesses_normal', [])
    missing_ingredients = session.get('missing_ingredients_normal', [])
    print(missing_ingredients)

    nb_trouves = session['nb_trouves_normal']

    ingredient = request.args.get('ingr')
    if ingredient:
        ingredient_upper = ingredient.upper()
        result = correctIngredient(ingredient_upper, cocktail)
        guesses.insert(0, {"ingredient": ingredient.capitalize(), "result": result})
        if ingredient_upper in missing_ingredients:
            missing_ingredients.remove(ingredient_upper)
            nb_trouves += 1
        session['guesses_normal'] = guesses
        session.modified = True
        session['missing_ingredients_normal'] = missing_ingredients
        session['nb_trouves_normal'] = nb_trouves
        if len(missing_ingredients) == 0:
            return redirect('/scoreboard')
        return redirect(url_for('game'))

    return render_template(
        'game.html',
        cocktail=cocktail,
        guesses=guesses,
        remaining_seconds=remaining_seconds,
        _=_
    )


@app.route('/game-easy')
def game_easy():
    if 'cocktail_easy' not in session:
        cocktail = chooseCocktail()
        session['cocktail_easy'] = cocktail
        session['guesses_easy'] = []
        session['end_time_easy'] = time.time() + 60

        # Initialiser les données pour le mode facile
        ingredients = get_ingredients(cocktail)
        session['missing_ingredients_easy'] = ingredients
        session['nb_trouves_easy'] = 0
        session['nb_total_easy'] = len(ingredients)

    cocktail = session['cocktail_easy']
    guesses = session.get('guesses_easy', [])
    missing_ingredients = session.get('missing_ingredients_easy', [])
    nb_trouves = session.get('nb_trouves_easy', 0)

    ingredients_with_images = []
    for i in range(1, 16):
        ingredient_key = f"strIngredient{i}"
        if cocktail.get(ingredient_key):
            ingredient_name = cocktail[ingredient_key]
            ingredient_image = f"https://www.thecocktaildb.com/images/ingredients/{ingredient_name}-Small.png"
            ingredients_with_images.append({
                "name": ingredient_name,
                "image": ingredient_image
            })

    ingredient = request.args.get('ingr')
    if ingredient:
        ingredient_upper = ingredient.upper()
        result = correctIngredient(ingredient_upper, cocktail)
        guesses.insert(0, {"ingredient": ingredient.capitalize(), "result": result})

        if ingredient_upper in missing_ingredients:
            missing_ingredients.remove(ingredient_upper)
            nb_trouves += 1

        session['guesses_easy'] = guesses
        session['missing_ingredients_easy'] = missing_ingredients
        session['nb_trouves_easy'] = nb_trouves
        session.modified = True

        # Vérifier si tous les ingrédients ont été trouvés
        if len(missing_ingredients) == 0:
            return redirect('/scoreboard-easy')

        return redirect(url_for('game_easy'))

    end_time = session.get('end_time_easy', time.time() + 60)
    remaining_seconds = end_time - time.time()
    if remaining_seconds < 0:
        remaining_seconds = 0
        return redirect('/scoreboard-easy')

    return render_template(
        'game_easy.html',
        cocktail=cocktail,
        ingredients=ingredients_with_images,
        guesses=guesses,
        remaining_seconds=int(remaining_seconds)
    )


@app.route('/next')
def next_cocktail():
    session.pop('cocktail_normal', None)
    session.pop('guesses_normal', None)
    session.pop('missing_ingredients_normal', None)
    session.pop('nb_trouves_normal', None)
    session.pop('nb_total_normal', None)
    session['end_time_normal'] = time.time() + 60
    return redirect('/game')


@app.route('/next-easy')
def next_cocktail_easy():
    session.pop('cocktail_easy', None)
    session.pop('guesses_easy', None)
    session.pop('missing_ingredients_easy', None)
    session.pop('nb_trouves_easy', None)
    session.pop('nb_total_easy', None)
    session['end_time_easy'] = time.time() + 60
    return redirect('/game-easy')


@app.route('/rejouer')
def rejouer():
    # Nettoyer seulement les données du mode normal
    language = session.get('language')
    session.pop('cocktail_normal', None)
    session.pop('guesses_normal', None)
    session.pop('missing_ingredients_normal', None)
    session.pop('nb_trouves_normal', None)
    session.pop('nb_total_normal', None)
    session.pop('remaining_seconds_normal', None)
    session.pop('end_time_normal', None)
    return redirect(url_for('game'))


@app.route('/rejouer-easy')
def rejouer_easy():
    # Nettoyer seulement les données du mode facile
    language = session.get('language')
    session.pop('cocktail_easy', None)
    session.pop('guesses_easy', None)
    session.pop('missing_ingredients_easy', None)
    session.pop('nb_trouves_easy', None)
    session.pop('nb_total_easy', None)
    session.pop('end_time_easy', None)
    return redirect(url_for('game_easy'))


@app.route('/scoreboard')
def scoreboard():
    con = get_db_connection()

    # Detection d'une fin de partie en mode normal
    game_end = ('cocktail_normal' in session)
    player_name = request.args.get('name')

    if game_end and player_name:
        cocktail_name = session['cocktail_normal']['strDrink']
        nb_trouves = session.get('nb_trouves_normal', 0)
        nb_total = session.get('nb_total_normal', 0)
        temps = 60 - session.get('remaining_seconds_normal', 0)

        game_end = False
        bd = con.cursor()
        bd.execute(
            "INSERT INTO scores (nom, cocktail, ingredients_trouves, ingredients_total, temps, mode) VALUES (?, ?, ?, ?, ?, ?)",
            (player_name, cocktail_name, nb_trouves, nb_total, temps, 'normal'))
        con.commit()

        # Nettoyer la session
        session.pop('cocktail_normal', None)
        session.pop('guesses_normal', None)
        session.pop('missing_ingredients_normal', None)
        session.pop('nb_trouves_normal', None)
        session.pop('nb_total_normal', None)
        session.pop('remaining_seconds_normal', None)

    bd = con.cursor()
    bd.execute(
        "SELECT nom, cocktail, ingredients_trouves, ingredients_total, temps, mode FROM scores WHERE mode='normal' ORDER BY temps ASC, ingredients_trouves DESC")
    rows = bd.fetchall()
    con.close()

    # calcul du ratio et tri
    scores = []
    for i, row in enumerate(rows):
        nom, cocktail, ingr_trouves, ingr_total, temps, mode = row
        ratio = ingr_trouves / ingr_total if ingr_total > 0 else 0
        scores.append((i + 1, nom, cocktail, ingr_trouves, ingr_total, temps, ratio))

    return render_template('score.html', scores=scores, game_end=game_end, mode='normal')


@app.route('/scoreboard-easy')
def scoreboard_easy():
    con = get_db_connection()

    # Detection d'une fin de partie en mode facile
    game_end = ('cocktail_easy' in session)
    player_name = request.args.get('name')

    if game_end and player_name:
        cocktail_name = session['cocktail_easy']['strDrink']
        nb_trouves = session.get('nb_trouves_easy', 0)
        nb_total = session.get('nb_total_easy', 0)
        end_time = session.get('end_time_easy', time.time())
        temps = 60 - (end_time - time.time())
        if temps < 0:
            temps = 60

        game_end = False
        bd = con.cursor()
        bd.execute(
            "INSERT INTO scores (nom, cocktail, ingredients_trouves, ingredients_total, temps, mode) VALUES (?, ?, ?, ?, ?, ?)",
            (player_name, cocktail_name, nb_trouves, nb_total, temps, 'easy'))
        con.commit()

        # Nettoyer la session
        session.pop('cocktail_easy', None)
        session.pop('guesses_easy', None)
        session.pop('missing_ingredients_easy', None)
        session.pop('nb_trouves_easy', None)
        session.pop('nb_total_easy', None)

    bd = con.cursor()
    bd.execute(
        "SELECT nom, cocktail, ingredients_trouves, ingredients_total, temps, mode FROM scores WHERE mode='easy' ORDER BY temps ASC, ingredients_trouves DESC")
    rows = bd.fetchall()
    con.close()

    # calcul du ratio et tri
    scores = []
    for i, row in enumerate(rows):
        nom, cocktail, ingr_trouves, ingr_total, temps, mode = row
        ratio = ingr_trouves / ingr_total if ingr_total > 0 else 0
        scores.append((i + 1, nom, cocktail, ingr_trouves, ingr_total, temps, ratio))

    return render_template('score.html', scores=scores, game_end=game_end, mode='easy')


def get_db_connection():
    return sqlite3.connect('score.db', check_same_thread=False)


def init_db():
    con = get_db_connection()
    bd = con.cursor()

    try:
        bd.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                cocktail TEXT NOT NULL,
                ingredients_trouves INTEGER NOT NULL,
                ingredients_total INTEGER NOT NULL,
                temps DECIMAL NOT NULL,
                mode TEXT DEFAULT 'normal'
            )
        """)
        print("Table 'scores' créée ou déjà existante.")
    except OperationalError as e:
        print(_("Erreur :"), e)
    finally:
        con.commit()
        con.close()


if __name__ == '__main__':
    init_db()
    app.run(debug=True)