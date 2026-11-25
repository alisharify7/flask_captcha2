"""
* flask_captcha2 OSS
* author: github.com/alisharify7
* email: alisharifyofficial@gmail.com
* license: see LICENSE for more details.
* Copyright (c) 2023 - ali sharifi
* https://github.com/alisharify7/flask_captcha2
"""

# build in
import base64
import hashlib
import hmac
import secrets
import string
from random import SystemRandom

from captcha.image import ImageCaptcha

# libs
from flask import Flask, current_app, session
from markupsafe import Markup

# flask-captcha2
from flask_captcha2 import excep as ex


class BaseImageCaptcha:
    """Base default configuration class for image captcha"""

    ENABLE: bool = True
    LOG: bool = True
    LENGTH: int = 6  # length of captcha
    SESSION_KEY_NAME: str = "flask-captcha2-image-captcha-answer"

    HEIGHT: int = 220
    WIDTH: int = 180

    INCLUDE_LETTERS: bool = False
    INCLUDE_NUMERIC: bool = True
    INCLUDE_PUNCTUATION: bool = False

    _letters: str = string.ascii_lowercase
    _punctuations: str = string.punctuation
    _numbers: str = string.digits

    # https://stackoverflow.com/questions/54672594/why-is-random-random-not-secure-in-python
    random = SystemRandom()  # https://docs.python.org/3/library/random.html

    @property
    def LETTERS(self):
        """getter method for letters"""
        return self._letters

    @LETTERS.setter
    def LETTERS(self, value: str):
        """letters setter, make sure imput is str value."""
        if not isinstance(value, str):
            raise ValueError(
                f"letters {value} must be a string not a {type(value)}"
            )
        else:
            self._letters = value

    @property
    def NUMBERS(self):
        return self._numbers

    @NUMBERS.setter
    def NUMBERS(self, value: str):
        """numbers settter, make sure the input is a str value"""
        if not isinstance(value, str):
            raise ValueError(
                f"numbers {value} must be a string not a {type(value)}"
            )
        else:
            self._numbers = value

    @property
    def PUNCTUATIONS(self):
        return self._punctuations

    @PUNCTUATIONS.setter
    def PUNCTUATIONS(self, value: str):
        if not isinstance(value, str):
            raise ValueError(
                f"punctuation must be a string not a {type(value)}"
            )
        else:
            self._punctuations = value

    def random_number(self, length: int) -> list:
        """return a list contains only numbers randomly with fixed length of input args"""
        return [secrets.choice(self.NUMBERS) for i in range(length)]

    def random_punctuation(self, length: int) -> list:
        """return a list contains only punctuation randomly with fixed length of input args"""
        return [secrets.choice(self.PUNCTUATIONS) for i in range(length)]

    def random_letters(self, length: int) -> list:
        """return a list contains only alphabet randomly with fixed length of input args"""
        return [secrets.choice(self.LETTERS) for i in range(length)]

    def shuffle_list(self, list_captcha: list) -> None:
        """This Method take a list and shuffle the list randomly"""
        self.random.shuffle(list_captcha)


class SessionImageCaptcha(BaseImageCaptcha):
    def __init__(self, app: Flask, **kwargs):
        """
        constructor method.

        :param app: Flask application
        :type app: Flask

        this method can accept a flask app and extract configs from app.config it self,
        or you can pass the config directly using kwargs.

        :example of direct passing app:
            ..code-block:: python
                $> app.config.update(config_dict)
                $> FlaskImageCaptcha(app=app)

        :example passing config directly:
            ..code-block:: python
                $> FlaskImageCaptcha(CAPTCHA_IMAGE_ENABLE=True,  etc)


        Available config params:
         :param CAPTCHA_IMAGE_ENABLE: status of the captcha, is it enable or off
         :type CAPTCHA_IMAGE_ENABLE: bool

         :param CAPTCHA_IMAGE_LOG: log the messages in the `stdout` or not
         :type CAPTCHA_IMAGE_LOG: bool

         :param CAPTCHA_IMAGE_CAPTCHA_LENGTH: length of CAPTCHA code in image
         :type CAPTCHA_IMAGE_CAPTCHA_LENGTH: int

         :param CAPTCHA_IMAGE_INCLUDE_LETTERS: include the alphabet (a-z) in the captcha code or not
         :type CAPTCHA_IMAGE_INCLUDE_LETTERS: bool

         :param CAPTCHA_IMAGE_INCLUDE_NUMERIC: include the numbers in the captcha code
         :type CAPTCHA_IMAGE_INCLUDE_NUMERIC: bool

         :param CAPTCHA_IMAGE_INCLUDE_PUNCTUATION: include the punctuation in the captcha code or not
         :type CAPTCHA_IMAGE_INCLUDE_PUNCTUATION: bool

         :param CAPTCHA_IMAGE_HEIGHT: height of the captcha image
         ؛type CAPTCHA_IMAGE_HEIGHT: bool

         :param CAPTCHA_IMAGE_WIDTH: width of the captcha image
         :type CAPTCHA_IMAGE_WIDTH: int

         :param CAPTCHA_IMAGE_SESSION_KEY_NAME: name of the captcha answer in the user session, [Optional],
         don't touch this if you don't know what it is
         :type CAPTCHA_IMAGE_SESSION_KEY_NAME: str


        """
        if app:
            if not isinstance(app, Flask):
                raise ex.NotFlaskApp(f"object {app} is not a flask instance!,")
            self.init_app(app=app, namespace=kwargs.get("NAMESPACE", "default"))
        else:
            # object config
            self.LOG = kwargs.get("CAPTCHA_IMAGE_LOG")
            self.ENABLE = kwargs.get("CAPTCHA_IMAGE_ENABLE")

            self.LETTERS = kwargs.get("CAPTCHA_IMAGE_LETTERS")  # setter call
            self.NUMBERS = kwargs.get("CAPTCHA_IMAGE_NUMBERS")  # setter call
            self.PUNCTUATIONS = kwargs.get(
                "CAPTCHA_IMAGE_PUNCTUATIONS"
            )  # setter call

            # session config
            self.SESSION_KEY_NAME = kwargs.get(
                "CAPTCHA_IMAGE_SESSION_KEY_NAME"
            )

            # image configs
            self.INCLUDE_LETTERS = kwargs.get("CAPTCHA_IMAGE_INCLUDE_LETTERS")
            self.INCLUDE_NUMERIC = kwargs.get("CAPTCHA_IMAGE_INCLUDE_NUMERIC")
            self.INCLUDE_PUNCTUATION = kwargs.get(
                "CAPTCHA_IMAGE_INCLUDE_PUNCTUATION"
            )
            self.NAMESPACE = kwargs.get("NAMESPACE", "default")
            self.WIDTH = kwargs.get("CAPTCHA_IMAGE_WIDTH")
            self.HEIGHT = kwargs.get("CAPTCHA_IMAGE_HEIGHT")
            self.LENGTH = kwargs.get("CAPTCHA_IMAGE_CAPTCHA_LENGTH")
            self._captcha_image_generator = ImageCaptcha(
                height=self.HEIGHT, width=self.WIDTH
            )

    def init_app(self, app: Flask, namespace: str = "default"):
        """
        app init method, use this method when you using factory design and
        want to separate your extensions in  different file.
        """
        if not isinstance(app, Flask):
            raise ex.NotFlaskApp(f"object {app} is not a flask instance!,")

        self.__init__(
            app=None,
            CAPTCHA_IMAGE_LOG=app.config.get("CAPTCHA_IMAGE_LOG", self.LOG),
            CAPTCHA_IMAGE_ENABLE=app.config.get(
                "CAPTCHA_IMAGE_ENABLE", self.ENABLE
            ),
            CAPTCHA_IMAGE_LETTERS=app.config.get(
                "CAPTCHA_IMAGE_LETTERS", self.LETTERS
            ),
            CAPTCHA_IMAGE_NUMBERS=app.config.get(
                "CAPTCHA_IMAGE_NUMBERS", self.NUMBERS
            ),
            CAPTCHA_IMAGE_PUNCTUATIONS=app.config.get(
                "CAPTCHA_IMAGE_PUNCTUATIONS", self.PUNCTUATIONS
            ),
            CAPTCHA_IMAGE_SESSION_KEY_NAME=app.config.get(
                "CAPTCHA_IMAGE_SESSION_KEY_NAME", self.SESSION_KEY_NAME
            ),
            CAPTCHA_IMAGE_INCLUDE_LETTERS=app.config.get(
                "CAPTCHA_IMAGE_INCLUDE_LETTERS", self.INCLUDE_LETTERS
            ),
            CAPTCHA_IMAGE_INCLUDE_NUMERIC=app.config.get(
                "CAPTCHA_IMAGE_INCLUDE_NUMERIC", self.INCLUDE_NUMERIC
            ),
            CAPTCHA_IMAGE_INCLUDE_PUNCTUATION=app.config.get(
                "CAPTCHA_IMAGE_INCLUDE_PUNCTUATION", self.INCLUDE_PUNCTUATION
            ),
            CAPTCHA_IMAGE_WIDTH=app.config.get(
                "CAPTCHA_IMAGE_WIDTH", self.WIDTH
            ),
            CAPTCHA_IMAGE_HEIGHT=app.config.get(
                "CAPTCHA_IMAGE_HEIGHT", self.HEIGHT
            ),
            CAPTCHA_IMAGE_CAPTCHA_LENGTH=app.config.get(
                "CAPTCHA_IMAGE_CAPTCHA_LENGTH", self.LENGTH
            ),
            NAMESPACE=namespace,
        )

    def render_widget(self, *args, **kwargs) -> Markup:
        """Render captcha widget image in template"""
        return self.__generate(*args, **kwargs)

    def __generate(self, *args, **kwargs) -> Markup:
        """
        Generate image captcha base on given args.

        don't call this method directly, use `renderWidget` instead !.


        :param include_numbers: include the numbers (0-9) in the captcha or not
        :type include_numbers: bool

        :param include_letters: include the alphabet (a-z) in the captcha or not
        :type include_letters: bool

        :param include_punctuations: include the punctuations (symbols) in the captcha or not
        :type include_punctuations: bool

        """
        if not self.ENABLE:
            return Markup(" ")

        numeric = kwargs.get("include_numbers", self.INCLUDE_NUMERIC)
        letters = kwargs.get("include_letters", self.INCLUDE_LETTERS)
        punctuation = kwargs.get(
            "include_punctuations", self.INCLUDE_PUNCTUATION
        )

        # single mode captcha options
        captcha_raw_code = []
        if numeric and not letters and not punctuation:
            captcha_raw_code += self.random_number(length=self.LENGTH)
        if letters and not numeric and not punctuation:
            captcha_raw_code += self.random_letters(length=self.LENGTH)
        if punctuation and not numeric and not letters:
            captcha_raw_code += self.random_punctuation(length=self.LENGTH)

        if len(captcha_raw_code) == 0:  # mix captcha mode
            selected = {}
            if punctuation:
                selected["punctuation"] = self.random_punctuation
            if numeric:
                selected["numeric"] = self.random_number
            if letters:
                selected["letter"] = self.random_letters

            total = sum([letters, numeric, punctuation])
            if not total:
                raise ValueError("Enable at least one CAPTCHA character type")
            each_round = self.LENGTH // total
            for each in selected:  # fill the gap
                captcha_raw_code += selected[each](length=each_round)

            captcha_raw_code += next(iter(selected.values()))(
                length=(self.LENGTH - len(captcha_raw_code))
            )  # fill the remainder with an enabled character type
            self.shuffle_list(captcha_raw_code)  # final shuffle

        captcha_raw_code = "".join(captcha_raw_code)
        image_data = self._captcha_image_generator.generate(captcha_raw_code)
        base64_captcha = base64.b64encode(image_data.getvalue()).decode(
            "ascii"
        )
        base64_captcha = f"data:image/png;base64, {base64_captcha}"
        self.set_answer(captcha_raw_code)

        # external args
        args = ""
        args += (
            f"class=\"{kwargs.get('class')}\"\t" if kwargs.get("class") else ""
        )  # css class
        args += (
            f"id=\"{kwargs.get('id')}\"\t" if kwargs.get("id") else ""
        )  # id
        args += (
            kwargs.get("dataset") + "\t" if kwargs.get("dataset") else ""
        )  # dataset
        args += (
            f"style=\"{kwargs.get('style')}\"\t" if kwargs.get("style") else ""
        )  # style
        args += f"{kwargs.get('event', '')}"  # js event

        return Markup(f"<img src='{base64_captcha}' {args}>")

    def is_verify(self, captcha_answer: str = "") -> bool:
        """Verify the answer of the image captcha

        :param captcha_answer: answer that user typed in.
        :type captcha_answer: str
        :return: True or False
        :rtype: bool
        """
        if not self.ENABLE:
            return True

        session_captcha_answer = self.get_answer()
        self.revoke_answer()
        if (
            not isinstance(session_captcha_answer, dict)
            or not session_captcha_answer.get("nonce")
            or not session_captcha_answer.get("digest")
            or not isinstance(captcha_answer, str)
            or not captcha_answer
        ):
            return False
        digest = self._answer_digest(
            session_captcha_answer["nonce"], captcha_answer
        )
        return hmac.compare_digest(session_captcha_answer["digest"], digest)

    def revoke_answer(self) -> None:
        """revoke answer from user's session
        this method will pop the answer from user's session
        """
        if self.SESSION_KEY_NAME in session:
            session.pop(self.SESSION_KEY_NAME)

    def set_answer(self, answer: str) -> None:
        """set captcha answer in user's session"""
        if self.ENABLE:
            nonce = secrets.token_hex(16)
            session[self.SESSION_KEY_NAME] = {
                "nonce": nonce,
                "digest": self._answer_digest(nonce, answer),
            }

    @staticmethod
    def _answer_digest(nonce: str, answer: str) -> str:
        key = current_app.secret_key
        if not key:
            raise ValueError("Flask SECRET_KEY is required for image CAPTCHA")
        if isinstance(key, str):
            key = key.encode("utf-8")
        return hmac.new(key, f"{nonce}:{answer}".encode(), hashlib.sha256).hexdigest()

    def get_answer(self) -> dict | None:
        """Get the stored answer digest and nonce from the user's session."""
        return session.get(self.SESSION_KEY_NAME, None)

    def __str__(self):
        return (
            f"<Flask-Captcha2.ImageSessionCaptcha namespace={self.NAMESPACE}>"
        )

    def __repr__(self):
        # TODO: for now
        return self.__str__()
