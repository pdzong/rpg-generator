import base64
import json
from polyfactory.factories.pydantic_factory import ModelFactory
from pydantic import BaseModel, ConfigDict, Field

from openai import OpenAI

class Character(BaseModel):

    model_config = ConfigDict(extra="forbid")

    name: str = Field(
        ..., description="Name of the hero referencing its characteristic", examples=["Borg the Barbarian"]
    )
    strength: int = Field(
        ..., description="Strength of the charactor (1-10)", examples=[8]
    )
    stamina: int = Field(
        ..., description="Stamina of the charactor (1-10)", examples=[3]
    )
    wisdom: int = Field(
        ..., description="Wisdom of the charactor (1-10)", examples=[4]
    )
    charisma: int = Field(
        ..., description="Charisma of the charactor (1-10)", examples=[2]
    )
    agility: int = Field(
        ..., description="Agility of the charactor (1-10)", examples=[6]
    )
    description: str = Field(..., description="Description of the character", examples=["Borg the Barbarian. Fierce warrior with somehow limited wit."])

    history: str = Field(..., description="Description of the characters history of life", examples=["Borg the Barbarian was born in some desolated land. His whole tribe was full of warriors and savages but all of them were slayed in some local conflict. He was sold into slavery but managed to escape and now looks for adventures and a good fight."])

SYSTEM_PROMPT = """
Create some character for the RPG game based on the input character_description.

Use the users input and invent some story, characteristics, etc. 

Keep the character aligned to the JSON schema. Return only the valid JSON
{character_example}
"""

class CharacterFactory(ModelFactory[Character]):
    __use_examples__ = True
    __check_model__ = True


def generate(character_description: str):
    client = OpenAI()

    example = CharacterFactory.build()
    example_json = json.dumps(
        example.model_dump(mode='json', exclude_none=True), indent=2
    )

    response = client.responses.parse(
        model="gpt-4.1-mini",
        input=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT.format(character_example=example_json)
            },
            {
                "role": "user",
                "content": character_description
            },
        ],
        text_format=Character
    )
    character = response.output_parsed
    print(type(character))
    print(character)

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=
        [
            {"role": "system",
            "content" : "Generate an image based on a characteristics of a RPG character provided in the input structure. The image should remain in the heroic fantasy stylistic and should be suitable for typical RPG character depiction."},
            {"role": "user",
             "content" : str(character.model_dump())}
        ],
        tools=[{"type": "image_generation"}]
    )

    image_data = [
        output.result
        for output in response.output
        if output.type == "image_generation_call"
    ]

    image_base64 = None
    if image_data:
        image_base64 = image_data[0]
        file_name = "_".join(character.name.split())
        with open(f"{file_name}.png", "wb") as f:
            f.write(base64.b64decode(image_base64))

    return character, image_base64


if __name__ == '__main__':
    description = input("Type your desired character.")
    character, _ = generate(description)