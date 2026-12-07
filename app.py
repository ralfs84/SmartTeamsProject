
from flask import Flask, render_template, request, redirect, url_for, session
from Dictionary import myList
import random

app = Flask(__name__)
app.secret_key = "change-this-to-a-secret-key"

RED = '\033[31m'
GREEN = '\033[32m'
YELLOW = '\033[33m'
RESET = '\033[0m'

MAX_ATTEMPTS = 7
WORD_LENGTH = 4


def new_game():
    x = random.randint(0, len(myList) - 1)
    answer = myList[x].lower().strip()

    session['answer'] = answer
    session['rows'] = []
    session['wrong'] = []
    session['game_over'] = False
    session['won'] = False


def check_guess(guess, answer):
    tanswer = answer
    tguess = guess

    ColourPrint = ""
    result = []

    for i in range(4):
        gcount = tguess.count(guess[i])
        acount = tanswer.count(guess[i])

        if tguess[i] == tanswer[i]:
            ColourPrint += GREEN + guess[i] + RESET
            result.append({
                'letter': guess[i],
                'colour': 'green'
            })

            tanswer = tanswer[:i] + " " + tanswer[i+1:]
            tguess = tguess[:i] + " " + tguess[i+1:]

        elif tguess[i] != tanswer[i] and tguess[i] in tanswer and gcount <= acount:
            ColourPrint += YELLOW + guess[i] + RESET
            result.append({
                'letter': guess[i],
                'colour': 'yellow'
            })

            tguess = tguess[:i] + " " + tguess[i+1:]

        else:
            ColourPrint += RED + guess[i] + RESET
            result.append({
                'letter': guess[i],
                'colour': 'red'
            })

            tguess = tguess[:i] + " " + tguess[i+1:]

    return result


@app.route('/', methods=['GET', 'POST'])
def index():

    if 'answer' not in session:
        new_game()

    if request.method == 'POST' and not session['game_over']:

        guess = request.form.get('guess', '')
        guess = guess.lower().strip()

        valid_words = [word.lower().strip() for word in myList]

        if len(guess) != WORD_LENGTH:
            return render_template(
                'index.html',
                error="Your guess must be 4 letters!",
                rows=session['rows'],
                wrong=session['wrong'],
                attempts=len(session['rows']),
                game_over=session['game_over'],
                won=session['won']
            )

        if guess not in valid_words:
            return render_template(
                'index.html',
                error="Not a word! Try again.",
                rows=session['rows'],
                wrong=session['wrong'],
                attempts=len(session['rows']),
                game_over=session['game_over'],
                won=session['won']
            )

        answer = session['answer']

        if guess == answer:
            result = [
                {'letter': letter, 'colour': 'green'}
                for letter in guess
            ]

            rows = session['rows']
            rows.append(result)

            session['rows'] = rows
            session['game_over'] = True
            session['won'] = True

        else:
            result = check_guess(guess, answer)

            rows = session['rows']
            rows.append(result)

            session['rows'] = rows

            wrong = session['wrong']

            for tile in result:
                if tile['colour'] == 'red':
                    if tile['letter'] not in wrong:
                        wrong.append(tile['letter'])

            session['wrong'] = wrong

            if len(rows) >= MAX_ATTEMPTS:
                session['game_over'] = True
                session['won'] = False

    return render_template(
        'index.html',
        rows=session['rows'],
        wrong=session['wrong'],
        attempts=len(session['rows']),
        game_over=session['game_over'],
        won=session['won'],
        answer=session['answer'] if session['game_over'] else None,
        error=None
    )


@app.route('/new')
def restart():
    session.clear()
    new_game()
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)
